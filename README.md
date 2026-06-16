# 迷宫生成与寻路可视化
基于 pygame 的迷宫生成与 DFS / A* 可视化算法

## 功能特性
1. **迷宫生成**：使用 DFS 算法生成迷宫
2. **玩家手动控制**：使用方向键 WASD 可以控制玩家移动
3. **自动求解**：可以使用 DFS / A* 算法自动求解
4. **求解路径可视**：可以看到求解的路径
5. **可配置参数**： 通过 `data/config.json` 可以调整迷宫参数

## 技术栈
**语言**：`python 3.12.8`

**图形库**：`pygame 3.6.1`

**标准库**：`json`, `random`, `heapq`

##  运行指南
1. 安装依赖：
```bash
pip install pygame -i https://pypi.tuna.tsinghua.edu.cn/simple
```

## 操作说明
1. **玩家移动**：玩家按`W A S D`来上下左右移动
2. **自动求解**：单击`A* 或 DFS`按钮实现对应算法的自动求解

## 效果演示
**A*算法演示**
<p align="center">
  <img src="assets/mazeAStar.gif" alt="A星算法演示" width="400">
</p>

**DFS算法演示**
<p align="center">
  <img src="assets/mazeDFS.gif" alt="DFS算法演示" width="400">
</p>