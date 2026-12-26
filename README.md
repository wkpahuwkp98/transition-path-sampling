# 过渡路径采样与双向射击

从同一构型向前和向后各跑一段 MD，什么情况下可以得到一条反应路径？怎样知道自己采到的各种路径具有正确的相对概率？

**[阅读完整讲义 · TPS.md](TPS.md)**

![两向射击产生一条新的候选路径](figures/shooting.png)

## 从哪里开始

|问题|对应内容|
|---|---|
|一条轨迹的概率怎样计算|第一、二章，条件概率与五帧路径的完整枚举|
|为什么拒绝后还要统计旧路径|第三章，详细平衡和 Metropolis 接受率|
|如何选点、改变速度、反向传播|第四、五章，双向射击及可变长度修正|
|十次射击有五次成功意味着什么|第六章，承诺概率的离散和连续推导、置信区间|
|如何判断两个面是否相邻，怎样拼接变胞轨迹|第七章，局域拓扑、持续判据、NPH 与时间反演|
|路径比例能否直接换算速率|第八、九章，通量、路径相关性和练习|

## 动手做

在仓库根目录运行以下命令。只需 Python 3.9 或更高版本的标准库。

```bash
python examples/shoot.py
```

脚本枚举所有允许的五帧路径，再用十万次双向射击试探估计相同的分布。尝试把计数语句移入接受分支，看看结果如何变化。

离散模型用来验证采样算法，固体案例用来练习结构判据和路径拼接。一个能产生成功轨迹的发射程序，仍需对照第四章检查其提议与接受规则。

## 相关讲义

[PLUMED 与 MetaD](https://github.com/wkpahuwkp98/plumed-metadynamics)　[Deep-TDA](https://github.com/wkpahuwkp98/deep-tda)　[TPS](TPS.md)

其他主题可参阅 [FSSH 与非绝热动力学](https://github.com/wkpahuwkp98/cp2k-nac-fssh/blob/main/FSSH.md) 和 [激子与激发态的多体理论](https://github.com/wkpahuwkp98/gw-bse-wannier-lrtddft/blob/main/exciton-tddft.md)。
