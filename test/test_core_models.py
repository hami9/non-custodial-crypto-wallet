"""Unit tests for core domain models in src.core."""

from dataclasses import fields
from datetime import datetime, timezone
import unittest

import src.core as core
from src.core.account import Account, BIP84_PURPOSE
from src.core.address import Address, AddressChain
from src.core.category import InterfaceCategory
from src.core.network import Network
from src.core.secret_root import SecretRoot
from src.core.wallet import InactiveWalletError, Wallet, WalletStatus


class TestNetworkModel(unittest.TestCase):
    """Verify Network enum values and BIP-44 coin types."""

    def test_mainnet_properties(self) -> None:
        """Mainnet uses coin type 0 and is not a test network."""
        self.assertEqual(Network.BITCOIN_MAINNET.coin_type, 0)
        self.assertFalse(Network.BITCOIN_MAINNET.is_test_network)

    def test_testnet_properties(self) -> None:
        """Testnet uses coin type 1 and is marked as a test network."""
        self.assertEqual(Network.BITCOIN_TESTNET.coin_type, 1)
        self.assertTrue(Network.BITCOIN_TESTNET.is_test_network)


class TestSecretRootModel(unittest.TestCase):
    """Verify metadata-only SecretRoot behavior and validation."""

    def test_create_trims_label_and_sets_utc_timestamp(self) -> None:
        """Factory generates UUID, trims label, and sets aware UTC time."""
        root: SecretRoot = SecretRoot.create("  Primary Root  ")
        self.assertTrue(root.root_id)
        self.assertEqual(root.label, "Primary Root")
        self.assertEqual(root.created_at.tzinfo, timezone.utc)

    def test_rejects_empty_fields(self) -> None:
        """Empty or whitespace-only identifiers and labels are rejected."""
        with self.assertRaises(ValueError):
            SecretRoot.create("   ")
        with self.assertRaises(ValueError):
            SecretRoot(root_id=" ", label="Valid")

    def test_rejects_non_string_and_invalid_timestamp(self) -> None:
        """Non-string fields and non-datetime timestamps raise TypeError."""
        with self.assertRaises(TypeError):
            SecretRoot(root_id="root-1", label=123)  # type: ignore[arg-type]
        with self.assertRaises(TypeError):
            SecretRoot(
                root_id="root-1",
                label="Root",
                created_at="2026-01-01",  # type: ignore[arg-type]
            )

    def test_contains_no_secret_fields(self) -> None:
        """SecretRoot must not define mnemonic, seed, entropy, or key fields."""
        field_names: set[str] = {f.name.lower() for f in fields(SecretRoot)}
        forbidden: set[str] = {
            "mnemonic",
            "seed",
            "entropy",
            "private_key",
            "passphrase",
            "master_key",
        }
        self.assertTrue(field_names.isdisjoint(forbidden))


class TestInterfaceCategoryModel(unittest.TestCase):
    """Verify UI-only InterfaceCategory behavior and constraints."""

    def test_create_and_rename(self) -> None:
        """Categories can be created with UUIDs and renamed safely."""
        category: InterfaceCategory = InterfaceCategory.create("  Savings ")
        self.assertTrue(category.category_id)
        self.assertEqual(category.name, "Savings")
        category.rename("  Cold Storage  ")
        self.assertEqual(category.name, "Cold Storage")

    def test_rejects_empty_name(self) -> None:
        """Empty names are rejected on create and rename."""
        with self.assertRaises(ValueError):
            InterfaceCategory.create("")
        category: InterfaceCategory = InterfaceCategory.create("Daily")
        with self.assertRaises(ValueError):
            category.rename("   ")

    def test_ui_only_fields(self) -> None:
        """Category has no cryptographic, root, key, or address fields."""
        field_names: set[str] = {f.name for f in fields(InterfaceCategory)}
        self.assertEqual(field_names, {"category_id", "name", "created_at"})


class TestWalletModel(unittest.TestCase):
    """Verify WalletStatus invariants and Wallet lifecycle behavior."""

    def test_wallet_status_only_active_and_inactive(self) -> None:
        """Only Active and Inactive states are allowed; no Archived state."""
        self.assertEqual(
            {status.value for status in WalletStatus},
            {"Active", "Inactive"},
        )

    def test_backward_compatible_direct_init(self) -> None:
        """Direct init with original three positional/keyword args works."""
        wallet: Wallet = Wallet(
            wallet_id="w-1",
            root_id="r-1",
            wallet_name="Personal Wallet",
        )
        self.assertEqual(wallet.wallet_id, "w-1")
        self.assertEqual(wallet.root_id, "r-1")
        self.assertEqual(wallet.wallet_name, "Personal Wallet")
        self.assertIs(wallet.status, WalletStatus.ACTIVE)
        self.assertIsNone(wallet.category_id)
        self.assertIsInstance(wallet.created_at, datetime)

    def test_create_rename_and_category(self) -> None:
        """Wallet supports factory creation, renaming, and category changes."""
        wallet: Wallet = Wallet.create(
            root_id="r-1",
            wallet_name="  Main Wallet ",
            category_id="  cat-1 ",
        )
        self.assertTrue(wallet.wallet_id)
        self.assertEqual(wallet.wallet_name, "Main Wallet")
        self.assertEqual(wallet.category_id, "cat-1")

        wallet.rename("  Spending  ")
        self.assertEqual(wallet.wallet_name, "Spending")

        wallet.assign_category("cat-2")
        self.assertEqual(wallet.category_id, "cat-2")
        wallet.assign_category(None)
        self.assertIsNone(wallet.category_id)

    def test_active_and_inactive_send_enforcement(self) -> None:
        """Inactive wallets cannot initiate outgoing transfers."""
        wallet: Wallet = Wallet.create(root_id="r-1", wallet_name="Vault")
        self.assertTrue(wallet.can_send())
        wallet.require_can_send()

        wallet.deactivate()
        self.assertIs(wallet.status, WalletStatus.INACTIVE)
        self.assertFalse(wallet.can_send())
        with self.assertRaises(InactiveWalletError):
            wallet.require_can_send()

        wallet.activate()
        self.assertIs(wallet.status, WalletStatus.ACTIVE)
        self.assertTrue(wallet.can_send())
        wallet.require_can_send()

    def test_validation_rejects_invalid_values(self) -> None:
        """Invalid status, empty strings, and blank category are rejected."""
        with self.assertRaises(TypeError):
            Wallet.create(
                root_id="r-1",
                wallet_name="Bad Status",
                status="Archived",  # type: ignore[arg-type]
            )
        with self.assertRaises(ValueError):
            Wallet.create(root_id="r-1", wallet_name="   ")
        wallet: Wallet = Wallet.create(root_id="r-1", wallet_name="Valid")
        with self.assertRaises(ValueError):
            wallet.assign_category(" ")


class TestAccountModel(unittest.TestCase):
    """Verify Account BIP-84 derivation paths and validation."""

    def test_derivation_paths_for_mainnet_and_testnet(self) -> None:
        """Derivation path reflects purpose, network coin type, and index."""
        mainnet_acc: Account = Account.create(
            wallet_id="w-1",
            root_id="r-1",
            network=Network.BITCOIN_MAINNET,
            account_index=0,
        )
        self.assertEqual(mainnet_acc.purpose, BIP84_PURPOSE)
        self.assertEqual(mainnet_acc.coin_type, 0)
        self.assertEqual(mainnet_acc.derivation_path, "m/84'/0'/0'")
        self.assertFalse(mainnet_acc.has_transaction_history)

        testnet_acc: Account = Account.create(
            wallet_id="w-1",
            root_id="r-1",
            network=Network.BITCOIN_TESTNET,
            account_index=0,
        )
        self.assertEqual(testnet_acc.coin_type, 1)
        self.assertEqual(testnet_acc.derivation_path, "m/84'/1'/0'")

    def test_multiple_account_indices_and_history_flag(self) -> None:
        """Distinct account indices map cleanly and history can be marked."""
        for idx in (0, 1, 2):
            acc: Account = Account.create(
                wallet_id="w-1",
                root_id="r-1",
                network=Network.BITCOIN_TESTNET,
                account_index=idx,
            )
            self.assertEqual(acc.derivation_path, f"m/84'/1'/{idx}'")
            acc.mark_transaction_history()
            self.assertTrue(acc.has_transaction_history)

    def test_validation_rejects_invalid_account_fields(self) -> None:
        """Negative/bool indices, invalid purpose, and bad network fail."""
        with self.assertRaises(ValueError):
            Account.create(
                wallet_id="w-1",
                root_id="r-1",
                network=Network.BITCOIN_TESTNET,
                account_index=-1,
            )
        with self.assertRaises(TypeError):
            Account.create(
                wallet_id="w-1",
                root_id="r-1",
                network=Network.BITCOIN_TESTNET,
                account_index=True,
            )
        with self.assertRaises(TypeError):
            Account.create(
                wallet_id="w-1",
                root_id="r-1",
                network="bitcoin_testnet",  # type: ignore[arg-type]
                account_index=0,
            )
        with self.assertRaises(TypeError):
            Account.create(
                wallet_id="w-1",
                root_id="r-1",
                network=Network.BITCOIN_TESTNET,
                account_index=0,
                purpose=False,
            )
        with self.assertRaises(ValueError):
            Account.create(
                wallet_id="w-1",
                root_id="r-1",
                network=Network.BITCOIN_TESTNET,
                account_index=0,
                purpose=0,
            )


class TestAddressModel(unittest.TestCase):
    """Verify Address creation, chain enum, usage flag, and validation."""

    def test_create_external_and_internal_addresses(self) -> None:
        """External (0) and internal (1) addresses store metadata properly."""
        external: Address = Address.create(
            account_id="acc-1",
            network=Network.BITCOIN_TESTNET,
            value="tb1qexampleexternaladdress000000000000000000",
            chain=AddressChain.EXTERNAL,
            address_index=0,
            derivation_path="m/84'/1'/0'/0/0",
        )
        self.assertEqual(external.chain, 0)
        self.assertFalse(external.is_used)
        external.mark_used()
        self.assertTrue(external.is_used)

        internal: Address = Address.create(
            account_id="acc-1",
            network=Network.BITCOIN_TESTNET,
            value="tb1qexampleinternaladdress000000000000000000",
            chain=AddressChain.INTERNAL,
            address_index=1,
            derivation_path="m/84'/1'/0'/1/1",
        )
        self.assertEqual(internal.chain, 1)

    def test_validation_rejects_invalid_address_fields(self) -> None:
        """Bad index, chain, network, or derivation path are rejected."""
        with self.assertRaises(ValueError):
            Address.create(
                account_id="acc-1",
                network=Network.BITCOIN_TESTNET,
                value="tb1qtest",
                chain=AddressChain.EXTERNAL,
                address_index=-1,
                derivation_path="m/84'/1'/0'/0/0",
            )
        with self.assertRaises(TypeError):
            Address.create(
                account_id="acc-1",
                network=Network.BITCOIN_TESTNET,
                value="tb1qtest",
                chain=AddressChain.EXTERNAL,
                address_index=True,
                derivation_path="m/84'/1'/0'/0/0",
            )
        with self.assertRaises(TypeError):
            Address.create(
                account_id="acc-1",
                network=Network.BITCOIN_TESTNET,
                value="tb1qtest",
                chain=0,  # type: ignore[arg-type]
                address_index=0,
                derivation_path="m/84'/1'/0'/0/0",
            )
        with self.assertRaises(ValueError):
            Address.create(
                account_id="acc-1",
                network=Network.BITCOIN_TESTNET,
                value="tb1qtest",
                chain=AddressChain.EXTERNAL,
                address_index=0,
                derivation_path="84'/1'/0'/0/0",
            )
        with self.assertRaises(TypeError):
            Address.create(
                account_id="acc-1",
                network="mainnet",  # type: ignore[arg-type]
                value="bc1qtest",
                chain=AddressChain.EXTERNAL,
                address_index=0,
                derivation_path="m/84'/0'/0'/0/0",
            )


class TestCoreExports(unittest.TestCase):
    """Verify public re-exports from src.core."""

    def test_all_expected_symbols_exported(self) -> None:
        """Every core domain symbol must be importable from src.core."""
        expected: set[str] = {
            "Account",
            "Address",
            "AddressChain",
            "BIP84_PURPOSE",
            "InactiveWalletError",
            "InterfaceCategory",
            "Network",
            "SecretRoot",
            "Wallet",
            "WalletStatus",
        }
        self.assertEqual(set(core.__all__), expected)
        for name in expected:
            with self.subTest(symbol=name):
                self.assertTrue(hasattr(core, name))


if __name__ == "__main__":
    unittest.main()
