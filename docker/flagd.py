#!/usr/bin/env python3
"""Ledgerfall flag/info service for ledgerfall-master-accesscontrol."""
import json
import os
import re
import sys
import time

from flask import Flask, jsonify
from web3 import Web3

sys.path.insert(0, "/opt")
from generate_flags import flag_for  # noqa: E402

CTF_SECRET = os.environ["CTF_SECRET"]
RPC_URL = "http://127.0.0.1:8545"
ANVIL_LOG = "/opt/anvil.log"


def read_anvil_accounts():
    for _ in range(60):
        if os.path.exists(ANVIL_LOG):
            text = open(ANVIL_LOG).read()
            addrs = re.findall(r"\(\d+\)\s+(0x[0-9a-fA-F]{40})", text)
            keys = re.findall(r"\(\d+\)\s+(0x[0-9a-fA-F]{64})", text)
            if len(addrs) >= 10 and len(keys) >= 10:
                return list(zip(addrs[:10], keys[:10]))
        time.sleep(1)
    raise RuntimeError("never found 10 accounts + keys in anvil's log")


ACCOUNTS = read_anvil_accounts()
DEPLOYER = ACCOUNTS[0]
PLAYER_ACCOUNTS = ACCOUNTS[1:]
PLAYER_ADDRS = {Web3.to_checksum_address(a) for a, _ in PLAYER_ACCOUNTS}

ARTIFACT_PATH = "/opt/out/ConfigVault.sol/ConfigVault.json"
SOURCE_PATH = "/opt/src/ConfigVault.sol"

app = Flask(__name__)
w3 = Web3(Web3.HTTPProvider(RPC_URL))
state = {}


def wait_for_anvil():
    for _ in range(60):
        try:
            if w3.is_connected():
                return
        except Exception:
            pass
        time.sleep(1)
    raise RuntimeError("anvil never came up")


def deploy():
    with open(ARTIFACT_PATH) as f:
        artifact = json.load(f)
    abi = artifact["abi"]
    bytecode = artifact["bytecode"]["object"]

    deployer_addr = Web3.to_checksum_address(DEPLOYER[0])
    Contract = w3.eth.contract(abi=abi, bytecode=bytecode)
    nonce = w3.eth.get_transaction_count(deployer_addr)
    tx = Contract.constructor().build_transaction({
        "from": deployer_addr, "nonce": nonce,
        "gas": 1_000_000, "gasPrice": w3.to_wei(1, "gwei"),
    })
    signed = w3.eth.account.sign_transaction(tx, private_key=DEPLOYER[1])
    receipt = w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(signed.raw_transaction))
    address = receipt["contractAddress"]
    contract = w3.eth.contract(address=address, abi=abi)

    # Legitimate one-time setup call, exactly as the (missing) `initialized`
    # guard was supposed to only ever allow.
    nonce += 1
    tx = contract.functions.initialize(deployer_addr, 42).build_transaction({
        "from": deployer_addr, "nonce": nonce,
        "gas": 200_000, "gasPrice": w3.to_wei(1, "gwei"),
    })
    signed = w3.eth.account.sign_transaction(tx, private_key=DEPLOYER[1])
    w3.eth.wait_for_transaction_receipt(w3.eth.send_raw_transaction(signed.raw_transaction))

    state["address"] = address
    state["abi"] = abi
    state["contract"] = contract
    print(f"[flagd] ConfigVault deployed+initialized at {address}", flush=True)


def flag_n(n):
    return flag_for(n, CTF_SECRET)


@app.route("/")
def banner():
    with open(SOURCE_PATH) as f:
        source = f.read()
    accounts_txt = "\n".join(
        f"  [{i}] {addr}  (private key: {pk})" for i, (addr, pk) in enumerate(ACCOUNTS)
    )
    return (
        "== Ledgerfall Labs -- Case 5: ConfigVault ==\n\n"
        "RPC endpoint: this box's published RPC port, JSON-RPC / Anvil-compatible.\n"
        f"ConfigVault contract address: {state.get('address', '(deploying...)')}\n"
        "Already initialized once by the deploy script, exactly as intended.\n\n"
        "Dev accounts (fixed test mnemonic, no real value -- use any of [1]-[9] "
        "as your own wallet; [0] is reserved for the box's own deployer):\n"
        f"{accounts_txt}\n\n"
        "Contract source:\n"
        f"{source}\n\n"
        "Check GET /flags for your current progress.\n"
    ), 200, {"Content-Type": "text/plain"}


@app.route("/flags")
def flags():
    out = {}
    out["1"] = flag_n(1)
    out["2"] = flag_n(2)

    contract = state["contract"]
    current_owner = contract.functions.owner().call()
    deployer_addr = Web3.to_checksum_address(DEPLOYER[0])
    out["3"] = flag_n(3) if contract.functions.configValue().call() != 42 else "locked -- call initialize() again first"

    out["4"] = flag_n(4) if current_owner != deployer_addr else "locked -- owner hasn't moved yet"

    solved = any(current_owner == a for a in PLAYER_ADDRS)
    out["5"] = flag_n(5) if solved else "locked -- owner must land on one of your own accounts"

    return jsonify(out)


if __name__ == "__main__":
    wait_for_anvil()
    deploy()
    app.run(host="0.0.0.0", port=8547)
