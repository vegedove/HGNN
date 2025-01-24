import maxminddb
import pandas as pd
import folium

def get_location_from_country(ip):
    reader = maxminddb.open_database('GeoLite2-City.mmdb')
    try:
        response = reader.get(ip)
        if response:
            latitude = response.get('location', {}).get('latitude')
            longitude = response.get('location', {}).get('longitude')
            return latitude, longitude
        else:
            return None, None
    except Exception as e:
        return None, None
    finally:
        reader.close()

def extract_ipv4_and_save(file_path):
    # 读取 Excel 文件
    df = pd.read_excel(file_path)
    # 提取 IPv4 地址
    df['ipv4_addresses'] = df['or_addresses'].apply(lambda x: pd.Series([x]) if isinstance(x, str) else pd.Series(x)).stack().str.extractall(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})')[0].groupby(level=0).apply(list)
    # 将结果保存回原 Excel 文件
    df.to_excel(file_path, index=False)

def process_ips_in_excel(file_path):
    df = pd.read_excel(file_path)
    latitudes = []
    longitudes = []
    for ip in df['ipv4_addresses']:
        if ip:  # 仅处理非空 IP 地址
            ip = ip[2:-2]
            lat, lon = get_location_from_country(ip)
            latitudes.append(lat)
            longitudes.append(lon)
    df['latitude'] = latitudes
    df['longitude'] = longitudes
    df.to_excel(file_path, index=False)

def plot_nodes_on_map(excel_file):
    # 读取 Excel 文件
    df = pd.read_excel(excel_file)
    # 创建一个世界地图对象
    m = folium.Map(location=[0, 0], zoom_start=2, tiles='OpenStreetMap')
    # 遍历 DataFrame，添加标记
    for index, row in df.iterrows():
        folium.Marker(
            location=[row['latitude'], row['longitude']],
            popup=f"Lat: {row['latitude']}, Lon: {row['longitude']}"
        ).add_to(m)
        if index > 100:
            break
    # 保存地图为 HTML 文件
    m.save(r'D:\2024-11\code\GEOIP\nodes_map2.html')

extract_ipv4_and_save('all_tor_nodes.xlsx')
process_ips_in_excel('all_tor_nodes.xlsx')
# plot_nodes_on_map('all_tor_nodes.xlsx')
