import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import silhouette_score
from sklearn.metrics import pairwise_distances_argmin_min
from sklearn.datasets import make_blobs
from sklearn.cluster import KMeans
from geopy.distance import geodesic
from geopy.point import Point


def geodesic_distance(point1, point2):
    if not isinstance(point1, (list, tuple, np.ndarray) or len(point1)!= 2):
        raise ValueError("point1 must be a list, tuple, or numpy array with two elements (latitude and longitude).")
    if not isinstance(point2, (list, tuple, np.ndarray) or len(point2)!= 2):
        raise ValueError("point2 must be a list, tuple, or numpy array with two elements (latitude and longitude).")
    point1 = Point(*point1)
    point2 = Point(*point2)
    return geodesic(point1, point2).kilometers


def kmeans_geodesic_clustering(coordinates, num_clusters):
    kmeans = KMeans(n_clusters=num_clusters, init='k-means++', n_init=10, random_state=42)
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
    return labels


def elbow_method(coordinates, labels, k, sse):
    centroids = np.array([np.mean(coordinates[labels == i], axis=0) for i in range(k)])
    sse.append(np.sum([np.sum((coordinates[labels == i] - centroids[i]) ** 2) for i in range(k)]))
    return sse


def silhouette_method(coordinates, labels, k, silhouette_scores):
    silhouette_avg = silhouette_score(coordinates, labels)
    silhouette_scores.append(silhouette_avg)
    return silhouette_scores


def gap_statistic(coordinates, labels, k, gaps, n_refs=3):
    def ref_dataset(coordinates):
        shape = coordinates.shape
        a = np.random.uniform(np.min(coordinates, axis=0), np.max(coordinates, axis=0), size=shape)
        return a

    def calculate_wk(labels):
        centroids = np.array([np.mean(data[labels == i], axis=0) for i in range(clusters)])
        wcss = 0
        for i in range(clusters):
            cluster_points = data[labels == i]
            wcss += np.sum((cluster_points - centroids[i]) ** 2)
        return wcss

    w_k = calculate_wk(labels)
    wkb = np.mean([calculate_wk(k, ref_dataset(coordinates)) for _ in range(n_refs)])
    gap = np.log(wkb) - np.log(w_k)
    gaps.append(gap)
    return gaps


def combined_clustering_evaluation(excel_file):
    df = pd.read_excel(excel_file)
    if 'latitude' not in df.columns or 'longitude' not in df.columns:
        print("The 'latitude' or 'longitude' column does not exist in the Excel file.")
        return
    coordinates = np.column_stack((df['latitude'].values, df['longitude'].values))
    sse = []
    silhouette_scores = []
    # gaps = []
    for k in range(2, 50):
        labels = kmeans_geodesic_clustering(coordinates, k)
        sse = elbow_method(coordinates, labels, k, sse)
        silhouette_scores = silhouette_method(coordinates, labels, k, silhouette_scores)
        # gaps = gap_statistic(coordinates, labels, k, gaps)


    print(sse)
    print("")
    print(silhouette_scores)
    # 绘制肘部法则图
    plt.figure(figsize=(15, 5))
    plt.subplot(1, 3, 1)
    plt.plot(range(2, 50), sse, marker='o', linestyle='--')
    plt.xlabel('Number of clusters (k)')
    plt.ylabel('Sum of squared errors (SSE)')
    plt.title('Elbow Method')

    # 绘制轮廓系数图
    plt.subplot(1, 3, 2)
    plt.plot(range(2, 50), silhouette_scores, marker='o', linestyle='--')
    plt.xlabel('Number of clusters (k)')
    plt.ylabel('Silhouette Score')
    plt.title('Silhouette Method')
    plt.savefig('plot_silhouette.png')

    # # 绘制 Gap 统计量图
    # plt.subplot(1, 3, 3)
    # plt.plot(range(1, 11), gaps, marker='o', linestyle='--')
    # plt.xlabel('Number of clusters (k)')
    # plt.ylabel('Gap Statistic')
    # plt.title('Gap Statistic Method')
    # plt.tight_layout()
    # plt.show()


# 调用函数，将 'your_excel_file.xlsx' 替换为实际的 Excel 文件路径
combined_clustering_evaluation(r'D:\2024-11\code\GEOIP\all_tor_nodes.xlsx')