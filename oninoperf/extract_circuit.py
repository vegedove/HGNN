import json
import csv
import base64
import os
import datetime


def extract_and_save_data(json_data, csv_file_path):
    # 从 json 数据中提取所需信息
    data = json_data.get('data', {})
    if len(data) >= 1:
        Tor_dict = next(iter(data.values())).get('tor', {})
        circuits_d1 = Tor_dict.get('circuits', {})
        pairs_d2 = Tor_dict.get('streams', {})
        extracted_data = []
        for stream_id in pairs_d2:
            sub_dict = pairs_d2.get(stream_id, {})
            circuit_id = sub_dict.get('circuit_id')
            elapsed_seconds = sub_dict.get('elapsed_seconds', {})
            if any(item[0] == 'USER:SUCCEEDED' for item in elapsed_seconds):
                succeeded = 1
            else:
                succeeded = 0
            # 在 d2 的 circuits 中查找 circuit 的详细信息
            circuits_info = circuits_d1.get(circuit_id, {})
            if len(circuits_info) == 0:
                continue
            delay = circuits_info.get('buildtime_seconds')
            path = circuits_info.get('path')
            if len(path) < 3:
                continue
            first_hop = identity2finger(path[0][0])
            f_d = path[0][1]
            second_hop = identity2finger(path[1][0])
            s_d = path[1][1] - f_d
            third_hop = identity2finger(path[2][0])
            t_d = path[2][1] - s_d - f_d
            if circuits_info is None:
                continue
            extracted_data.append([stream_id, circuit_id, delay, first_hop, second_hop, third_hop, succeeded, f_d, s_d, t_d])

        # 将提取的数据存储到 csv 文件中
        file_exists = os.path.exists(csv_file_path)
        with open(csv_file_path, 'a', newline='') as csvfile:
            writer = csv.writer(csvfile)
            if not file_exists:
                # 仅在文件不存在时添加表头
                writer.writerow(
                    ['Stream ID', 'Circuit ID', 'Delay', 'First_hop', 'Second_hop', 'Third_hop', 'Succeeded', 'F_d', 'S_d', 'T_d'])
            for row in extracted_data:
                writer.writerow(row)


def identity2finger(identity):
    result = identity.split('~')[0][1:]
    return result


def process_folder(folder_path, csv_file_path):
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.endswith('.json'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r') as file:
                        json_data = json.load(file)
                        extract_and_save_data(json_data, csv_file_path)
                except FileNotFoundError:
                    print(f"文件 {file_path} 未找到，请检查文件路径。")


# 存储数据的 CSV 文件路径
csv_file_path = 'extract_circuit_2025-1-19.csv'


# 要处理的大文件夹路径
folder_path = r"D:\2024-11\code\HGNN\pythonProject\data_download\onionperf-recent-2025-01-19"


# 提取并保存数据
process_folder(folder_path, csv_file_path)