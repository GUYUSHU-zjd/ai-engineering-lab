import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs
from matplotlib.patches import Ellipse
from matplotlib.colors import ListedColormap
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import time
import os

# 设置中文字体和图形样式
plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False

def create_kmeans_visualization():
    """创建K-Means聚类可视化并自动保存到当前目录"""
    
    # 生成示例数据
    np.random.seed(42)
    X, true_labels = make_blobs(n_samples=300, centers=4, cluster_std=0.7, 
                                random_state=42, center_box=(-8, 8))
    
    # 应用K-Means聚类
    kmeans = KMeans(n_clusters=4, random_state=42)
    kmeans_labels = kmeans.fit_predict(X)
    centers = kmeans.cluster_centers_
    
    # 创建图形和自定义布局
    fig = plt.figure(figsize=(16, 14))
    
    # 使用GridSpec创建更灵活的布局
    gs = GridSpec(3, 3, figure=fig, height_ratios=[1.2, 1, 0.4], hspace=0.4, wspace=0.3)
    
    # 主图 - 占据左侧大部分空间
    ax_main = fig.add_subplot(gs[0:2, 0:2])
    
    # 3D图 - 右上角
    ax_3d = fig.add_subplot(gs[0, 2], projection='3d')
    
    # 边界图 - 右下角
    ax_boundary = fig.add_subplot(gs[1, 2])
    
    # 统计信息区域 - 底部
    ax_stats = fig.add_subplot(gs[2, :])
    
    # 使用美观的配色方案
    colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4']
    cmap = ListedColormap(colors)
    
    # 1. 主图：2D聚类结果
    sizes = 80 + 40 * (X[:, 0] - X[:, 0].min()) / (X[:, 0].max() - X[:, 0].min())
    scatter = ax_main.scatter(X[:, 0], X[:, 1], c=kmeans_labels, cmap=cmap, 
                             s=sizes, alpha=0.7, edgecolors='white', linewidth=0.5)
    
    # 绘制簇中心
    ax_main.scatter(centers[:, 0], centers[:, 1], c='white', marker='X', 
                   s=300, edgecolors='black', linewidth=2, zorder=10)
    ax_main.scatter(centers[:, 0], centers[:, 1], c=range(len(centers)), 
                   cmap=cmap, marker='X', s=200, zorder=11)
    
    # 为每个簇添加置信椭圆
    for i, center in enumerate(centers):
        cluster_points = X[kmeans_labels == i]
        if len(cluster_points) > 1:
            cov = np.cov(cluster_points.T)
            lambda_, v = np.linalg.eig(cov)
            lambda_ = np.sqrt(lambda_)
            
            ellipse = Ellipse(xy=center, width=lambda_[0]*1.8, height=lambda_[1]*1.8,
                             angle=np.rad2deg(np.arccos(v[0, 0])), 
                             fill=False, linestyle='--', linewidth=1.5, 
                             color=colors[i], alpha=0.7)
            ax_main.add_patch(ellipse)
    
    ax_main.set_xlabel('特征 1', fontsize=12, fontweight='bold')
    ax_main.set_ylabel('特征 2', fontsize=12, fontweight='bold')
    ax_main.set_title('K-Means聚类结果 (主视图)', fontsize=14, fontweight='bold', pad=15)
    ax_main.grid(True, alpha=0.3)
    ax_main.set_facecolor('#f8f9fa')
    
    # 添加图例
    legend_elements = [
        mpatches.Patch(color=colors[i], label=f'簇 {i+1}') 
        for i in range(4)
    ]
    ax_main.legend(handles=legend_elements, loc='upper right', framealpha=0.9)
    
    # 2. 3D聚类可视化
    Z = np.sin(X[:, 0] * 0.3) + np.cos(X[:, 1] * 0.3)
    scatter_3d = ax_3d.scatter(X[:, 0], X[:, 1], Z, c=kmeans_labels, cmap=cmap,
                              s=30, alpha=0.7, depthshade=True)
    
    centers_Z = np.sin(centers[:, 0] * 0.3) + np.cos(centers[:, 1] * 0.3)
    ax_3d.scatter(centers[:, 0], centers[:, 1], centers_Z, c='white', marker='X',
                 s=120, edgecolors='black', linewidth=2, depthshade=True)
    ax_3d.scatter(centers[:, 0], centers[:, 1], centers_Z, c=range(len(centers)),
                 cmap=cmap, marker='X', s=100, depthshade=True)
    
    ax_3d.set_xlabel('特征 1', fontsize=10)
    ax_3d.set_ylabel('特征 2', fontsize=10)
    ax_3d.set_zlabel('衍生特征', fontsize=10)
    ax_3d.set_title('3D视角', fontsize=12, fontweight='bold', pad=10)
    
    # 调整3D图视角
    ax_3d.view_init(elev=20, azim=45)
    
    # 3. 聚类边界可视化
    x_min, x_max = X[:, 0].min() - 1, X[:, 0].max() + 1
    y_min, y_max = X[:, 1].min() - 1, X[:, 1].max() + 1
    xx, yy = np.meshgrid(np.linspace(x_min, x_max, 80),
                         np.linspace(y_min, y_max, 80))
    
    Z = kmeans.predict(np.c_[xx.ravel(), yy.ravel()])
    Z = Z.reshape(xx.shape)
    
    ax_boundary.contourf(xx, yy, Z, alpha=0.3, cmap=cmap, levels=3)
    ax_boundary.contour(xx, yy, Z, colors='white', alpha=0.6, linewidths=0.5)
    
    ax_boundary.scatter(X[:, 0], X[:, 1], c=kmeans_labels, cmap=cmap, 
                       s=30, alpha=0.8, edgecolors='white', linewidth=0.3)
    
    ax_boundary.scatter(centers[:, 0], centers[:, 1], c='white', marker='X', 
                       s=150, edgecolors='black', linewidth=2, zorder=10)
    ax_boundary.scatter(centers[:, 0], centers[:, 1], c=range(len(centers)), 
                       cmap=cmap, marker='X', s=120, zorder=11)
    
    ax_boundary.set_xlabel('特征 1', fontsize=10)
    ax_boundary.set_ylabel('特征 2', fontsize=10)
    ax_boundary.set_title('决策边界', fontsize=12, fontweight='bold', pad=10)
    ax_boundary.grid(True, alpha=0.3)
    ax_boundary.set_facecolor('#f8f9fa')
    
    # 4. 统计信息区域
    ax_stats.axis('off')
    
    # 计算统计信息
    wcss = kmeans.inertia_
    silhouette_avg = None
    try:
        from sklearn.metrics import silhouette_score
        silhouette_avg = silhouette_score(X, kmeans_labels)
    except:
        pass
    
    cluster_sizes = [np.sum(kmeans_labels == i) for i in range(4)]
    
    # 创建统计信息文本
    stats_text = f"K-Means聚类分析报告\n"
    stats_text += f"• 数据集: {len(X)} 个样本, 2个特征\n"
    stats_text += f"• 聚类数: 4个簇\n"
    stats_text += f"• 簇大小: {', '.join([f'簇{i+1}: {size}' for i, size in enumerate(cluster_sizes)])}\n"
    stats_text += f"• 簇内平方和 (WCSS): {wcss:.2f}"
    
    if silhouette_avg:
        stats_text += f"\n• 平均轮廓系数: {silhouette_avg:.3f}"
    
    # 在统计区域添加文本框
    ax_stats.text(0.02, 0.7, stats_text, fontsize=11, va='top', 
                 bbox=dict(boxstyle="round,pad=0.5", facecolor="lightblue", alpha=0.7))
    
    # 整体调整
    plt.tight_layout()
    
    # 添加整体标题
    fig.suptitle('K-Means聚类算法综合分析', fontsize=18, fontweight='bold', y=0.95)
    
    # 自动保存图片到当前目录
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    filename = f"kmeans_clustering_analysis_{timestamp}.png"
    
    # 获取当前工作目录
    current_dir = os.getcwd()
    save_path = os.path.join(current_dir, filename)
    
    plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white', 
               pad_inches=0.2)
    
    print(f"K-Means聚类可视化图片已保存至: {save_path}")
    
    plt.show()
    
    return fig, save_path

# 直接执行函数
if __name__ == "__main__":
    print("正在生成K-Means聚类可视化...")
    fig, save_path = create_kmeans_visualization()
    print(f"完成! 图片已保存到: {save_path}")