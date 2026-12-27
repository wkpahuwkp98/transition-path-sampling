# 过渡路径采样与双向射击

从同一构型向前和向后各跑一段 MD，什么情况下可以得到一条反应路径？怎样知道自己采到的各种路径具有正确的相对概率？

**[阅读完整讲义 · TPS.md](TPS.md)**

![直接过去和经过中间态的路径，以及几种算法得到的占比](figures/langevin.png)

上图回答第二个问题。A 到 B 的路径有 38% 经过中间态 E。双向射击若漏掉路径长度的修正，会得到 71%，而每条轨迹看上去都没有毛病。

## 从哪里开始

|问题|对应内容|
|---|---|
|一条轨迹的概率怎样计算|第一、二章，条件概率与五帧路径的完整枚举|
|为什么拒绝后还要统计旧路径|第三章，详细平衡和 Metropolis 接受率|
|如何选点、改变速度、反向传播|第四、五章，双向射击及可变长度修正，第 5.5 节有带速度的程序|
|十次射击有五次成功意味着什么|第六章，承诺概率的离散和连续推导、置信区间|
|如何判断两个面是否相邻，怎样拼接变胞轨迹|第七章，局域拓扑、持续判据、NPH 与时间反演|
|路径比例能否直接换算速率|第八、九章，通量、路径相关性和练习|

## 动手做

在仓库根目录运行以下命令。只需 Python 3.9 或更高版本的标准库。

```bash
python examples/shoot.py
python examples/langevin.py
```

`shoot.py` 枚举所有允许的五帧路径，再用十万次双向射击试探估计相同的分布，并给出误差。尝试把计数语句移入接受分支，看看结果如何变化。

`langevin.py` 在二维势能面上做带速度的双向射击，与普通动力学对照，还比较了两种常见的错误写法，大约需要一分钟。

讲义中的图由 `python figures/plot.py` 重画，另需 NumPy 和 Matplotlib 3.6 或更高版本。不同平台的长轨迹可能给出略有差异的路径占比，比较时请结合分块误差。

离散模型用来验证采样算法，固体案例用来练习结构判据和路径拼接。一个能产生成功轨迹的发射程序，仍需对照第四章检查其提议与接受规则。

## 相关讲义

[PLUMED 与 MetaD](https://github.com/wkpahuwkp98/plumed-metadynamics)　[Deep-TDA](https://github.com/wkpahuwkp98/deep-tda)　[TPS](TPS.md)

其他主题可参阅 [FSSH 与非绝热动力学](https://github.com/wkpahuwkp98/cp2k-nac-fssh/blob/main/FSSH.md) 和 [激子与激发态的多体理论](https://github.com/wkpahuwkp98/gw-bse-wannier-lrtddft/blob/main/exciton-tddft.md)。
