# last update V0.0.0
import uuid
from datetime import datetime


class Wallet:
    def __init__(self, wallet_id, root_id, wallet_name):
        self.wallet_id = wallet_id
        self.root_id = root_id
        self.wallet_name = wallet_name

wallet = Wallet(
    wallet_id=str(uuid.uuid4()),
    root_id=str(uuid.uuid4()),
    wallet_name="Personal Wallet"
)
