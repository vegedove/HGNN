import re
import datetime
import requests
import tarfile
import os
import lzma


def downloadFiles():
    current_date = datetime.datetime.now().date()
    year_month = current_date.strftime('%Y-%m')

    url = f"https://collector.torproject.org/archive/onionperf/onionperf-{year_month}.tar.xz"

    # 指定文件名
    current_dir = os.path.dirname(__file__)
    output_folder = current_dir
    # output_folder = "G:\\lixini code\\bandwidths collector"
    filename = os.path.join(output_folder, f"onionperf-{year_month}.tar.xz")

    # 判断是否已经下载历史文件
    filename_3 = os.path.join(current_dir, f"votes-{year_month}")
    if (os.path.exists(filename_3)):
        return

    # 发送 GET 请求以下载文件
    response = requests.get(url)
    if response.status_code == 200:
        os.makedirs(output_folder, exist_ok=True)
        # 将文件保存到当前目录
        with open(filename, 'wb') as file:
            file.write(response.content)

        # 解压文件
        with tarfile.open(filename, 'r:xz') as tar:
            tar.extractall(path=output_folder)

        print(f"文件 {filename} 下载并解压成功。")
    else:
        print(f"无法下载文件。HTTP 状态码：{response.status_code}")

def traverse_and_unzip(root_folder):
    # 遍历根文件夹下的所有子文件夹
    for root, dirs, _ in os.walk(root_folder):
        for sub_dir in dirs:
            sub_dir_path = os.path.join(root, sub_dir)
            # 遍历子文件夹中的文件
            for sub_root, _, sub_files in os.walk(sub_dir_path):
                for file in sub_files:
                    file_path = os.path.join(sub_root, file)
                    if file.endswith('.xz'):
                        try:
                            output_path = os.path.join(sub_root, file[:-3])
                            with lzma.open(file_path, 'rb') as xz_ref:
                                with open(output_path, 'wb') as out_file:
                                    out_file.write(xz_ref.read())
                            os.remove(file_path)
                        except Exception as e:
                            print(f"解压文件 {file_path} 时出错: {str(e)}")


if __name__ == '__main__':
    # downloadFiles()
    root_folder = r"D:\2024-11\code\HGNN\pythonProject\data_download\onionperf-2025-01"
    traverse_and_unzip(root_folder)