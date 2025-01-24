import pandas as pd
import ast

def transform_column(df, column_name):
    def transform_string(input_string):
        try:
            lst = ast.literal_eval(input_string)
            result = '|'.join(lst)
            return result
        except (ValueError, SyntaxError):
            return input_string


    df[column_name] = df[column_name].apply(transform_string)
    return df

def extract_and_expand_columns(excel_file_path, csv_file_path):
    # 读取 Excel 文件
    df = pd.read_excel(excel_file_path)
    # 选择所需的四列
    selected_columns = ['fingerprint', 'flags', 'latitude', 'longitude', 'observed_bandwidth']
    transform_column(df, 'flags')
    df = df[selected_columns]
    # # 标签列表包含以下 13 个标签
    # all_labels = ['Fast', 'Running', 'Stable', 'V2Dir', 'Valid', 'Exit', 'Guard', 'HSDir',
    #              'MiddleOnly', 'BadExit', 'Authority', 'Familiar', 'StaleDesc']
    # # 为每个标签创建新列，并根据是否包含该标签设置为 1 或 0
    # for label in all_labels:
    #     df[label] = df['flags'].apply(lambda x: 1 if label in x else 0)
    # # 删除原始的标签列
    # df.drop(columns=['flags'], inplace=True)
    # 将结果保存为 CSV 文件
    df.to_csv(csv_file_path, index=False)


# 示例使用
excel_file_path = r'D:\2024-11\code\HGNN\pythonProject\data_download\all_tor_nodes.xlsx'
csv_file_path = 'extract_node.csv'


extract_and_expand_columns(excel_file_path, csv_file_path)