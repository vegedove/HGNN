import pandas as pd


def merge_circuit_id_data(df):
    # 提取所需列
    selected_columns = ['Circuit ID', 'Delay', 'First_hop', 'Second_hop', 'Third_hop', 'Succeeded', 'F_d', 'S_d', 'T_d']
    df_selected = df[selected_columns]
    # 对相同的 'Circuit ID' 进行分组，并对 'Succeeded' 列求平均值，其他列取第一个值（因为它们都相同）
    df_merged = df_selected.groupby('Circuit ID').agg({
        'Delay': 'first',
        'First_hop': 'first',
        'Second_hop': 'first',
        'Third_hop': 'first',
        'Succeeded': 'mean',
        'F_d': 'first',
        'S_d': 'first',
        'T_d': 'first'
    }).reset_index()
    return df_merged

df = pd.read_csv(r'D:\2024-11\code\HGNN\pythonProject\oninoperf\extract_circuit_2025-1-19.csv')

def split_rows(df):
    # 创建三个新的数据帧，分别包含不同的 hop 列
    df_first_hop = df[['Circuit ID', 'Delay', 'First_hop', 'Succeeded', 'F_d', 'S_d', 'T_d']].copy()
    df_first_hop.rename(columns={'First_hop': 'Hop'}, inplace=True)
    df_second_hop = df[['Circuit ID', 'Delay', 'Second_hop', 'Succeeded', 'F_d', 'S_d', 'T_d']].copy()
    df_second_hop.rename(columns={'Second_hop': 'Hop'}, inplace=True)
    df_third_hop = df[['Circuit ID', 'Delay', 'Third_hop', 'Succeeded', 'F_d', 'S_d', 'T_d']].copy()
    df_third_hop.rename(columns={'Third_hop': 'Hop'}, inplace=True)
    # 合并三个数据帧
    result_df = pd.concat([df_first_hop, df_second_hop, df_third_hop], ignore_index=True)
    return result_df

merged_df = split_rows(merge_circuit_id_data(df))
merged_df.to_csv('merged_circuit_data.csv', index=False)