## Project
Develop a Non-Custodial cryptocurrency wallet with an initial focus on Bitcoin
Private keys and Secret Roots remain under user control and are never sent to company servers
The architecture must support adding more blockchain networks in the future

## Core Structure

### Secret Root

- Root for key generation
- Support multiple independent Secret Roots
- Support wallet recovery through Secret Root

### Wallet

- Each Wallet is linked to one Secret Root
- Multiple Wallets can be created from one Secret Root
- Each Wallet has an independent derivation path
- Support wallet renaming and status management

### Account

- Manage accounts within each Wallet
- Use the HD Wallet structure

### Address

- Generate and manage addresses
- Link each Address to its corresponding Account

### Interface Category

- Group Wallets in the user interface
- Does not generate new keys or addresses
- Does not change asset ownership

## System Modules

- "Client": User interface and local operations
- "Key Management": Key generation, derivation, recovery and storage
- "Wallet Management": Wallet creation and management
- "Account Management": Account management
- "Address Management": Address generation and management
- "Transaction Engine": Transaction creation, validation, signing and broadcasting
- "Network Manager": Blockchain communication
- "Storage": Data storage
- "Security": Security and operation integrity checks

## Wallet Creation

### First Launch

1. Generate Secret Root
2. Create First Wallet
3. Create Initial Account
4. Generate First Address

### Add Wallet

- Create New Wallet
- Import Existing Wallet

### Create New Wallet

- Use Existing Secret Root
- Generate New Secret Root

If only one Secret Root exists, it is selected automatically

If multiple Secret Roots exist, the user can select one

## Wallet Status

Two states are supported

- "Active": Can send and receive assets
- "Inactive": Can only view wallet information and receive assets

Inactive Wallets cannot initiate outgoing transfers

## Transaction

Simple Transfer is used to transfer assets between addresses

Main workflow

1. Select Source Wallet
2. Enter Destination Address
3. Validate Network and Address
4. Check Balance and Fee
5. Build Transaction
6. Validate Transaction
7. User Approval
8. Local Signing
9. Broadcast Transaction

The transaction data approved by the user must match the data being signed

## Bitcoin Standards

- BIP-39: Mnemonic
- BIP-32: HD Wallet
- BIP-43: Purpose
- BIP-44: Derivation Structure
- BIP-84: Native SegWit
- BIP-173: Bech32

Initial Derivation Path:

"m/84'/0'/0'"

Initial Address Type:

"Native SegWit (bc1q)"

## Development Roadmap

### Phase 1 — Core

- Project Structure
- Core Models
- Secret Root
- Wallet Management
- Account Management

### Phase 2 — Key Management

- Mnemonic Generation
- Key Derivation
- Address Generation
- Wallet Recovery
- Secure Storage

### Phase 3 — Network

- Bitcoin Test Network
- Balance
- Transaction History
- UTXO Management

### Phase 4 — Transactions

- Transaction Builder
- Fee Calculation
- Transaction Validation
- Local Signing
- Transaction Broadcast

### Phase 5 — Security

- Integrity Checks
- Security Tests
- Recovery Tests
- Transaction Tests

### Phase 6 — Client

- Wallet Interface
- Multi-Wallet Management
- Asset Overview
- Wallet Categories
- Settings
update at V0.0.0