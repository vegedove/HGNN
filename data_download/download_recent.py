import re
import datetime
import requests
import tarfile
import os
import lzma


def downloadFiles():
    current_date = datetime.datetime.now().date()
    # 计算前一天
    previous_day = current_date - datetime.timedelta(days=1)
    # 将结果转换为字符串
    year_month = previous_day.strftime("%Y-%m-%d")
    urls = [
        f"https://collector.torproject.org/recent/onionperf/{year_month}.op-us8a.onionperf.analysis.json.xz",
        f"https://collector.torproject.org/recent/onionperf/{year_month}.op-us8a-conflux.onionperf.analysis.json.xz",
        f"https://collector.torproject.org/recent/onionperf/{year_month}.op-hk8a.onionperf.analysis.json.xz",
        f"https://collector.torproject.org/recent/onionperf/{year_month}.op-hk8a-conflux.onionperf.analysis.json.xz",
        f"https://collector.torproject.org/recent/onionperf/{year_month}.op-de8a.onionperf.analysis.json.xz",
        f"https://collector.torproject.org/recent/onionperf/{year_month}.op-de8a-conflux.onionperf.analysis.json.xz"
    ]
    current_dir = os.path.dirname(__file__)
    folder_path = os.path.join(current_dir, f"onionperf-recent-{year_month}")
    # 确保存储文件的文件夹存在
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

    for i, url in enumerate(urls):
        # 从 URL 中提取文件名
        file_name = url.split('/')[-1]
        file_path = os.path.join(folder_path, file_name)

        # 下载文件
        try:
            response = requests.get(url)
            response.raise_for_status()
            with open(file_path, 'wb') as file:
                file.write(response.content)
            print(f"文件 {file_name} 下载完成，保存路径: {file_path}")

            # 解压文件
            if file_name.endswith('.xz'):
                extract_folder = os.path.join(folder_path, file_name[:-3])
                if not os.path.exists(extract_folder):
                    os.makedirs(extract_folder)
                with lzma.open(file_path, 'rb') as xz_file:
                    with open(os.path.join(extract_folder, file_name[:-3]), 'wb') as out_file:
                        out_file.write(xz_file.read())
                print(f"文件 {file_name} 解压完成，保存路径: {extract_folder}")

            # 删除原文件
            os.remove(file_path)
            print(f"文件 {file_name} 已删除。")
        except requests.RequestException as e:
            print(f"下载文件 {file_name} 失败: {e}")
        except lzma.LZMAError as e:
            print(f"解压文件 {file_name} 失败: {e}")
        except Exception as e:
            print(f"处理文件 {file_name} 时发生未知错误: {e}")


if __name__ == '__main__':
    downloadFiles()
