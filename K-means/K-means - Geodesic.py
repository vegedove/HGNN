import pandas as pd
import folium
import numpy as np
from sklearn.cluster import KMeans
from sklearn.cluster import MiniBatchKMeans
from sklearn.metrics import pairwise_distances_argmin_min
from geopy.distance import geodesic
from geopy.point import Point
from collections import Counter


def geodesic_distance(point1, point2):
    if not isinstance(point1, (list, tuple, np.ndarray)) or len(point1)!= 2:
        raise ValueError("point1 must be a list, tuple, or numpy array with two elements (latitude and longitude).")
    if not isinstance(point2, (list, tuple, np.ndarray)) or len(point2)!= 2:
        raise ValueError("point2 must be a list, tuple, or numpy array with two elements (latitude and longitude).")
    point1 = Point(*point1)
    point2 = Point(*point2)
    return geodesic(point1, point2).kilometers


def kmeans_geodesic_clustering(excel_file, num_clusters):
    df = pd.read_excel(excel_file)
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        print("The 'latitude' or 'longitude' column does not exist in the Excel file.")
        return
    # 提取经纬度数据，并将它们组合成 (latitude, longitude) 数组
    coordinates = np.column_stack((df['latitude'].values, df['longitude'].values))
    # kmeans = KMeans(n_clusters=num_clusters, init='k-means++', n_init=10, random_state=42)
    kmeans = MiniBatchKMeans(n_clusters=num_clusters, init='k-means++', n_init=10, random_state=42)
    kmeans.fit(coordinates)
    kmeans.fit(coordinates)
    cluster_centers = kmeans.cluster_centers_

    def geodesic_dist_matrix(coords1, coords2):
        if len(coords1.shape) == 1:
            coords1 = coords1.reshape(1, -1)
        if len(coords2.shape) == 1:
            coords2 = coords2.reshape(1, -1)
        n1 = coords1.shape[0]
        n2 = coords2.shape[0]
        dist_matrix = np.zeros((n1, n2))
        for i in range(n1):
            for j in range(n2):
                # 使用切片操作传递包含经纬度的一维数组
                dist_matrix[i][j] = geodesic_distance(coords1[i, :], coords2[j, :])
        return dist_matrix

    labels, _ = pairwise_distances_argmin_min(coordinates, cluster_centers, metric=geodesic_dist_matrix)
    df['cluster'] = labels
    print(Counter(labels))
    m = folium.Map(location=[0, 0], zoom_start=2)
    colors = ['red', 'blue', 'green', 'purple', 'orange', 'darkred', 'lightred', 'darkblue', 'darkgreen', 'cadetblue', 'darkpurple', 'pink', 'lightblue', 'lightgreen', 'gray', 'black', 'lightgray']
    # 为每个簇中心添加圆形标记
    for index, center in enumerate(cluster_centers):
        folium.Circle(
            location=[center[0], center[1]],
            radius=100000,  # 半径
            color=colors[index % len(colors)],
            fill=True,
            fill_color=colors[index % len(colors)],
            fill_opacity=0.5,
            popup=f"Cluster Center {index}"
        ).add_to(m)
    # 为每个数据点添加标记，根据所属簇分配颜色
    for index, row in df.iterrows():
        folium.CircleMarker(
            location=[row['latitude'], row['longitude']],
            radius=5,  # 点的半径
            color=colors[row['cluster'] % len(colors)],
            fill=True,
            fill_color=colors[row['cluster'] % len(colors)],
            fill_opacity=1,
            popup=f"Cluster: {row['cluster']}"
        ).add_to(m)
    m.save(r'D:\2024-11\code\GEOIP\nodes_clustered_map_BK.html')
    df.to_excel(r'D:\2024-11\code\GEOIP\clustered_results_BK.xlsx', index=False)

kmeans_geodesic_clustering(r'D:\2024-11\code\GEOIP\all_tor_nodes.xlsx', num_clusters=31)