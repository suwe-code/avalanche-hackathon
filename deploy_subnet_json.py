import json
import time
from datetime import datetime
import subprocess

def date_to_unix(date_str):
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return int(time.mktime(dt.timetuple()))

def read_contract_bytecode(file_path):
    with open(file_path, 'r') as f:
        return f.read().strip()

def generate_subnet_json(data):
    validators = []
    for v in data["validators"]:
        validators.append({
            'nodeID': v["nodeId"],
            'weight': v["stakeAmount"],
            'startTime': date_to_unix(v["stakeStart"]),
            'endTime': date_to_unix(v["stakeEnd"]),
            'rewardAddress': v["rewardAddress"]
        })

    predeploy_contracts = []
    for i, name in enumerate(data["contract_names"]):
        bytecode = read_contract_bytecode(data["contract_files"][i])
        predeploy_contracts.append({
            'name': name,
            'bytecode': bytecode,
            'constructorArgs': data.get("constructor_args", {}),
            'address': '0x0000000000000000000000000000000000001000'  # fixed example address
        })

    min_gas_price = 1000000 if data.get("special_transaction_fees", "").lower() == 'low' else 25000000000

    json_dict = {
        'name': data["chain_name"],
        'vm': 'subnet-evm',
        'genesis': {
            'config': {
                'chainId': data["chain_id"],
                'blockTime': int(data["block_time"].replace('s', '')),  # convert "3s" -> 3 (int)
                'gasLimit': data["gas_limit_per_block"],
                'minGasPrice': min_gas_price
            },
            'predeployContracts': predeploy_contracts
        },
        'staking': {
            'validators': validators
        }
    }
    return json_dict

def run_command(command, log_file):
    with open(log_file, 'a') as f:
        process = subprocess.Popen(command, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        stdout, stderr = process.communicate()

        f.write(f"Command: {command}\n")
        f.write("STDOUT:\n" + stdout + "\n")
        if stderr:
            f.write("STDERR:\n" + stderr + "\n")
        f.write("-" * 60 + "\n")

        return process.returncode == 0

def create_and_deploy_subnet(subnet_data):
    # Step 1: Generate JSON and save file
    json_content = generate_subnet_json(subnet_data)
    json_file = "subnet-config.json"
    with open(json_file, "w") as f:
        json.dump(json_content, f, indent=2)

    log_path = "log.txt"
    # Clear previous log
    open(log_path, 'w').close()

    # Step 2: Run avalanchego with the custom genesis file and network-id
    network_id = subnet_data["chain_id"]

    # Adjust the path to your avalanchego binary if needed
    avalanchego_cmd = f"avalanchego --genesis-file={json_file} --network-id={network_id}"

    print(f"Running: {avalanchego_cmd}")
    if not run_command(avalanchego_cmd, log_path):
        print("Failed to run avalanchego. See log.txt")
        return -1

    print("Avalanche subnet node started successfully!")
    return 0

# Example data you provided
subnet_data = {
    "chain_name": "asdf",
    "chain_id": 12233,
    "token_name": "avax",
    "token_symbol": "AVX",
    "initial_token_supply": 1000,
    "token_decimal_precision": 5,
    "block_time": "3s",
    "gas_limit_per_block": 150000000,
    "validatorCount": 3,
    "validators": [
        {
            "nodeId": "NodeID-xxxxxxxxxx01",
            "stakeAmount": 20,
            "stakeStart": "2025-08-05",
            "stakeEnd": "2025-08-20",
            "rewardAddress": "P-abc123..."
        },
        {
            "nodeId": "NodeID-xxxxxxxxxx03",
            "stakeAmount": 20,
            "stakeStart": "2025-08-05",
            "stakeEnd": "2025-08-20",
            "rewardAddress": "P-abc123..."
        },
        {
            "nodeId": "NodeID-xxxxxxxxxx05",
            "stakeAmount": 20,
            "stakeStart": "2025-08-05",
            "stakeEnd": "2025-08-20",
            "rewardAddress": "P-abc123..."
        }
    ],
    "network_type": "local",
    "contract_names": ["ERC20PresetMinterPauser"],
    "contract_files": ["erc20_bytecode.txt"],
    "constructor_args": {"name": "avax", "symbol": "AVX"},
    "special_transaction_fees": "low"
}

if __name__ == "__main__":
    result = create_and_deploy_subnet(subnet_data)
    print("Result code:", result)