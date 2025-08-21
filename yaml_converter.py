import yaml
import time
from datetime import datetime

def date_to_unix(date_str):
    # Convert YYYY-MM-DD to UNIX timestamp (seconds)
    dt = datetime.strptime(date_str, "%Y-%m-%d")
    return int(time.mktime(dt.timetuple()))

def read_contract_bytecode(file_path):
    with open(file_path, 'r') as f:
        return f.read().strip()

def generate_subnet_yaml(data):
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
            'address': '0x0000000000000000000000000000000000001000'  # example fixed address
        })

    min_gas_price = 1000000 if data["special_transaction_fees"] == 'low' else 25000000000

    yaml_dict = {
        'name': data["chain_name"],
        'vm': 'subnet-evm',
        'genesis': {
            'config': {
                'chainId': data["chain_id"],
                'blockTime': data["block_time"],
                'gasLimit': data["gas_limit_per_block"],
                'minGasPrice': min_gas_price
            },
            'predeployContracts': predeploy_contracts
        },
        'staking': {
            'validators': validators
        }
    }
    return yaml.dump(yaml_dict, sort_keys=False)

# Example use:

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
            "stakeStart": "2025-08-05",  # YYYY-MM-DD from UI picker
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

yaml_content = generate_subnet_yaml(subnet_data)
with open("subnet-config.yaml", "w") as f:
    f.write(yaml_content)