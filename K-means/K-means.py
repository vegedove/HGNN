import pandas as pd  
from sklearn.cluster import KMeans 
from sklearn.manifold import TSNE 
import matplotlib.pyplot as plt 
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号
 
inputfile = r'D:\2024-11\code\K-means\consumption_data.xlsx'
outputfile = r'D:\2024-11\code\K-means\data_type.xlsx'
k = 3 #聚类的类别
iteration = 500 #聚类最大循环次数
data = pd.read_excel(inputfile, index_col = 'Id') #读取数据
data_zs = 1.0*(data - data.mean())/data.std() #数据标准化
model = KMeans(n_clusters = k,n_init='auto',max_iter = iteration)
model.fit(data_zs) #开始聚类
#简单打印结果
r1 = pd.Series(model.labels_).value_counts() #统计各个类别的数目
r2 = pd.DataFrame(model.cluster_centers_) #找出聚类中心
r = pd.concat([r2, r1], axis = 1) 
r.columns = list(data.columns) + [u'类别数目'] 
print(r)
#详细输出原始数据及其类别
r = pd.concat([data, pd.Series(model.labels_, index = data.index)], axis = 1)  #详细输出
r.columns = list(data.columns) + [u'聚类类别']
r.to_excel(outputfile) 
#自定义作图函数
def density_plot(data): 
  import matplotlib.pyplot as plt 
  plt.rcParams['font.sans-serif'] = ['SimHei'] #用来正常显示中文标签
  plt.rcParams['axes.unicode_minus'] = False #用来正常显示负号
  p = data.plot(kind='kde', linewidth = 2, subplots = True, sharex = False)
  [p[i].set_ylabel(u'密度') for i in range(k)]
  plt.legend()
  return plt
pic_output = r'D:\2024-11\code\K-means\pd_' #概率密度图文件名前缀
# for i in range(k):
#   density_plot(data[r[u'聚类类别']==i]).savefig(u'%s%s.png' %(pic_output, i))
 
tsne = TSNE(n_components=2, perplexity=5)
tsne.fit_transform(data_zs)  # 进行数据降维
tsne = pd.DataFrame(tsne.embedding_, index=data_zs.index)  # 转换数据格式
d = tsne[r[u'聚类类别'] == 0]
plt.plot(d[0], d[1], 'r.')
d = tsne[r[u'聚类类别'] == 1]
plt.plot(d[0], d[1], 'go')
d = tsne[r[u'聚类类别'] == 2]
plt.plot(d[0], d[1], 'b*')
plt.show()