import requests
import pandas as pd
import json


def fetch_all_nodes():
    base_url = "https://onionoo.torproject.org/details"
    all_nodes = []
    offset = 0
    limit = 50  # 每次请求的节点数量，可根据需要调整
    while True:
        url = f"{base_url}?limit={limit}&offset={offset}"
        try:
            response = requests.get(url)
            if response.status_code == 200:
                data = response.json()
                if not data.get('relays'):  # 如果没有更多的节点信息，退出循环
                    break
                all_nodes.extend(data.get('relays'))
                offset += limit
            else:
                print(f"Failed to fetch data. Status code: {response.status_code}")
                break
        except Exception as e:
            print(f"An error occurred: {e}")
            break
    return all_nodes


def save_nodes_to_excel(nodes):
    # 将节点列表转换为 DataFrame
    df = pd.DataFrame(nodes)
    # 将 DataFrame 存储为 Excel 文件
    df.to_excel('all_tor_nodes.xlsx', index=False)


if __name__ == "__main__":
    # 调用函数获取节点信息
    nodes = fetch_all_nodes()
    # 调用函数将节点信息保存为 Excel 文件
    save_nodes_to_excel(nodes)