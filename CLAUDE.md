# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 仓库性质

这不是软件工程项目，而是 MSE 2010 课程的实验数据 + 出图工作区：

- [plot_line_scatter.py](plot_line_scatter.py) —— 仓库根的**出图脚手架**，课题组论文风格的 matplotlib 模板（单文件、无 CLI、无依赖清单）。
- [exp_1/data/](exp_1/data/) —— TA Instruments TMA Q400 仪器导出的原始曲线数据（只读，不要改）。
- [exp_1/process.py](exp_1/process.py) —— 把上面的原始 `.txt` 转成 ASCII `.dat`，输出到 [exp_1/processed_data/](exp_1/processed_data/)。
- [exp_1/plot_expansion.py](exp_1/plot_expansion.py) —— exp_1 专属出图脚本（应变对温差 + 线性拟合），输出到 [exp_1/figures/](exp_1/figures/)。曲线和拟合结果都从 `calc_cte.py` 导入。
- [exp_1/calc_cte.py](exp_1/calc_cte.py) —— 用应变–温差线性拟合法算 CTE 及其不确定度，输出 [exp_1/processed_data/cte.dat](exp_1/processed_data/cte.dat)。
- [exp_1/calc_density.py](exp_1/calc_density.py) —— 按同一文档的 A-2 节算试样密度及其不确定度，输出 [exp_1/processed_data/density.dat](exp_1/processed_data/density.dat)。
- [exp_1/latex/cte_fit_sample_1.tex](exp_1/latex/cte_fit_sample_1.tex) —— 教授要求的样品 1 线性拟合完整计算过程（英文，公式编号 A1–A43，`pdflatex` 编译两遍，插入的图来自 `../figures/`；∂α/∂L₀ 按 α = k·L₀⁻¹ 逐步推出 −k·L₀⁻² = −α/L₀，两种形式都有数值核对）。**里面的数字是手抄的，不会自动更新**：数据、`REF_TEMP`、拟合窗或不确定度参数一改，这份文档就要重算重写。
  - **文档的数字约定**（写在文档第 1 节「Conventions for numbers」）：
    - 读数照录，7 位有效数字；读数之差按小数位规则。
    - 对 1200 个点求的和（x̄、ȳ、S_xx、S_xy、S_yy、SSR）用全精度算，再引用为 7 位。
    - 此后**每一步都用前一步引用出来的值**来算：乘除开方取最少位数（保护位按 7 位计），加减对齐最粗的末位。这样读者用计算器能逐行复核。
    - L₀ 的 3 位限制作用在 α 整体上，在第 4 节处理；拟合内部 y_i 保留 ΔL_i 的 7 位。
    - 因此文档中间量与 cte.dat 未修约列可能在第 7 位不同（如 SE_b 0.9661825 对 0.9661831），报告值完全一致。
    - 残差表中 x < 100 °C 的行，x 只有 6 位，所以 ŷ、e 只到 10⁻²。
- [exp_4/metal/](exp_4/metal/) —— 三个钢试样的拉伸试验原始数据（只读，不要改），材料见其中的 `sample_list.txt`。同一实验的 [exp_4/polymer/](exp_4/polymer/)（六个聚合物拉伸文件，只读）2026-12-01 起处理，[exp_4/dsc/](exp_4/dsc/) 由用户在 TA Universal Analysis 里分析，本仓库没有处理脚本（见「exp_4/dsc/ 的 DSC 数据」）。
- [exp_4/process_metal.py](exp_4/process_metal.py) —— 把 `metal/` 的 `.txt` 转成 ASCII `.dat`（加工程应变、工程应力两列），输出到 [exp_4/processed_data/metal/](exp_4/processed_data/metal/)。
- [exp_4/plot_metal.py](exp_4/plot_metal.py) —— exp_4 金属部分的出图脚本（由脚手架复制），每个 `.dat` 一张工程应力–应变图，输出到 [exp_4/figures/metal/](exp_4/figures/metal/)。六张图都标出拟合窗和 O'，`-2` 的图上另有 0.2 % 偏移线、屈服强度 σ_s（菱形）、UTS（方块）和断裂点 ε_f（×），都由 `import calc_offset_yield` / `calc_elongation` 现算。
- [exp_4/calc_offset_yield.py](exp_4/calc_offset_yield.py) —— 用 0.2 % 偏移法算三个 `-2` 加载的屈服强度，输出 [exp_4/processed_data/metal/offset_yield.dat](exp_4/processed_data/metal/offset_yield.dat)。路径和列号从 `process_metal` 导入。
- [exp_4/D638.38935.pdf](exp_4/D638.38935.pdf) —— ASTM D638-14 塑料拉伸试验标准全文（17 页，只读），要点见「ASTM D638-14 要点」。金属用的 ASTM E8/E8M-21 也在 `exp_4/` 下。现行版 [exp_4/ASTM_D638-22.pdf](exp_4/ASTM_D638-22.pdf)（中英对照，只读）与 D638-14 技术内容相同，差别见「ASTM D638-14 要点」末尾。
- [exp_4/exp_4_Data.xlsx](exp_4/exp_4_Data.xlsx) —— 实验时记录的卡尺读数（只读，不要改）：金属的直径、标距、试验前后总长；聚合物的厚、宽、标距、断后标距；DSC 质量。
- [exp_4/calc_elongation.py](exp_4/calc_elongation.py) —— 金属的延伸率 %EL，分别用实测总长和应力–应变曲线（断裂点弹性卸载）两条路线算并对比，输出 [exp_4/processed_data/metal/elongation.dat](exp_4/processed_data/metal/elongation.dat)。用标准库直接读 `.xlsx`，本机没有 openpyxl。
- [exp_4/calc_toughness.py](exp_4/calc_toughness.py) —— 韧性：`-2` 应力–应变曲线到断裂点为止的面积（梯形积分），输出 [exp_4/processed_data/metal/toughness.dat](exp_4/processed_data/metal/toughness.dat)。
- [exp_4/calc_modulus.py](exp_4/calc_modulus.py) —— 弹性模量 E：在 `-1` 曲线上取峰值应力的 25–85 % 做线性拟合，输出 [exp_4/processed_data/metal/modulus.dat](exp_4/processed_data/metal/modulus.dat)。窗口选取和最小二乘复用 `calc_offset_yield` 的函数。
- [exp_4/summarize_metal.py](exp_4/summarize_metal.py) —— 每个样品一个汇总文件，含模量 E、屈服强度、UTS、%EL、韧性，输出到 [exp_4/processed_data/metal/summary/](exp_4/processed_data/metal/summary/)，文件名含材料名。写报告时查数据用这里。
- [exp_4/process_polymer.py](exp_4/process_polymer.py) —— 把 `polymer/` 的 `.txt` 转成 `.dat`，读写函数复用 `process_metal`，输出到 [exp_4/processed_data/polymer/](exp_4/processed_data/polymer/)（`<run>.dat`，run 为 `LDPE-1` 等）。载荷零点、断裂判据与金属不同，见「exp_4/polymer/ 的拉伸数据」。
- [exp_4/calc_elongation_polymer.py](exp_4/calc_elongation_polymer.py) —— 聚合物的 %EL：实测标距和弹性卸载线两条路线对比，输出 [exp_4/processed_data/polymer/elongation.dat](exp_4/processed_data/polymer/elongation.dat)。弹性线和 O' 取自 `calc_offset_yield_polymer`。
- [exp_4/calc_yield_point_polymer.py](exp_4/calc_yield_point_polymer.py) —— 聚合物按 ASTM D638 的拉伸强度和屈服点（3 位有效数字），输出 [exp_4/processed_data/polymer/yield_point.dat](exp_4/processed_data/polymer/yield_point.dat)。**报告用的聚合物屈服强度和拉伸强度都在这里**（屈服强度按 D638 取屈服点，教授 2026-12-07 确认）。
- [exp_4/calc_toughness_polymer.py](exp_4/calc_toughness_polymer.py) —— 聚合物的韧性：应力–应变曲线到断裂点（载荷归零处）为止的面积（梯形积分，同金属），输出 [exp_4/processed_data/polymer/toughness.dat](exp_4/processed_data/polymer/toughness.dat)。
- [exp_4/summarize_polymer.py](exp_4/summarize_polymer.py) —— 每个聚合物 run 一个汇总文件，含模量 E、D638 屈服强度、拉伸强度、%EL、韧性（头部附 0.2 % 偏移值作对照），输出到 [exp_4/processed_data/polymer/summary/](exp_4/processed_data/polymer/summary/)，文件名含材料和速度。写报告时查数据用这里。
- [exp_4/calc_offset_yield_polymer.py](exp_4/calc_offset_yield_polymer.py) —— 聚合物的 0.2 % 偏移法屈服强度，输出 [exp_4/processed_data/polymer/offset_yield.dat](exp_4/processed_data/polymer/offset_yield.dat)。**只作对照**（2026-12-02 至 12-07 曾作报告值，教授定为按 D638）。方法步骤导入 `calc_offset_yield`，拟合窗以第一个应力极大值为参照，按聚合物取（LDPE 10–50 %，HDPE 20–80 %），找交点的起点也不同。它的 `elastic_fit()` 给出各聚合物脚本共用的 O' 和弹性斜率。
- [exp_4/README.md](exp_4/README.md) —— 写给其他使用者的英文说明（2026-12-09）：目录、运行顺序、各脚本、方法要点、当前结果和局限。里面的结果表是快照，结果变了要手动同步。
- [exp_4/plot_polymer.py](exp_4/plot_polymer.py) —— 聚合物的应力–应变图（由 `plot_metal.py` 复制改写），每个 run 两张（全程图标 O'、σ_s、UTS 和断裂点 ε_f，起始段图标拟合窗、线性拟合线、O' 和拟合参数 E、R²），输出到 [exp_4/figures/polymer/](exp_4/figures/polymer/)。

没有 git、没有测试 / 构建 / lint、没有 requirements.txt。运行环境为系统 Python 3.13（matplotlib 3.10.3、numpy 2.2.6、scipy 1.18.0）。

## 全仓库约定：脚本放哪里

**仓库根的 [plot_line_scatter.py](plot_line_scatter.py) 是脚手架，不要为了某次出图去改它。** 每个实验的出图脚本放到对应的 `exp_<编号>/` 文件夹下（如 `exp_1/plot_expansion.py`），做法是把脚手架整份复制过去再改配置、加实验专属功能。

同理，实验专属的数据处理脚本也归各自的 `exp_<编号>/`（如 `exp_1/process.py`）。

`exp_<编号>/` 下的脚本路径一律以**脚本自身位置**为基准（`Path(__file__).resolve().parent`），从任意目录都能跑；脚手架用的是当前工作目录相对路径，这是二者刻意的差别。

## 全仓库约定：代码注释

**代码注释一律用英语写，且只写两件事：这段代码做什么、如何实现的。不要列举原因、权衡或反例。**

约束性信息（「不要改成 X」「升级后报错就删掉这段」）压成一行陈述句即可，不展开论证。运行时的报错 / 警告文本不受此约束，可以用中文。

## 全仓库约定：线性拟合至少 5 个点

**一个线性拟合至少要有 5 个点**（用户 2026-12-02 定）。现有拟合都满足：
- exp_1 的 CTE 每个样品 1200 点；
- exp_4 金属的偏移法 24–76 点，模量 113–120 点；
- 聚合物由 `calc_offset_yield_polymer.FIT_MIN_ROWS` = 5 保证（窗内不够时往下补行），只有 HDPE-3 例外：它在第一个极大值之前只有 2 个上升点。

## exp_4 报告：只报 3 位有效数字，不带不确定度

**教授 2026-12-07 说明：exp_4 的报告不要求计算不确定度。** 所以 exp_4 的所有报告值，包括 summary、各 `.dat` 的报告列和图上的数字，一律取 3 位有效数字，不带 ±。下面「不确定度」「有效数字与修约顺序」两节的规则只用于 exp_1，对 exp_4 不适用。
- **格式：≥ 1000 的值照写全数，不用科学计数法**（用户 2026-12-07 定）：1732 → `1730`、1935.8 → `1940`、1090.6 → `1090`。summary、`.dat` 的报告列和图上都是这样。
  - 由 `calc_offset_yield.LARGE_VALUE_NOTATION` = `"full"` 控制，所有 exp_4 脚本都经 `round_sig()` 取位数。
  - 这时末尾的 0 只是占位，不是有效数字（1730 是 3 位）。summary 头部写明了这一点，由 `notation_note()` 生成。
  - 原先的做法：末位有效数字落到个位左边时写科学计数法（`1.73e+03`，图上由 `round_sig_display()` 写成 1.73×10³），以避免尾零歧义。改回 `"scientific"` 即可恢复，summary 头部的说明会随之改写。
- **改动前的规则**：金属应力 4 位（按 A₀ 的 4 位）；模量写成 “46.4 ± 0.3 GPa（m ± 2SE_m）”；%EL 和 ε_f 按 0.01 mm 分辨率定位数；R² 写 5 位小数。
- **`calc_modulus`**：报告列只剩 E 和 R²（3 位），不再输出 2SE_m。SE（未修约）作为拟合诊断留在 `modulus.dat`。
- **测量输入不受这条约束**：A₀、L₀、卡尺读数等照原始记录写。
- **分析表不受这条约束**：`elongation.dat`、`toughness.dat` 等的未修约列是分析用的，不是报告值。

## 全仓库约定：不确定度（课程规定）

**分辨率直接作为不确定度，不除以 √12。** 这是本课程的规定，与 GUM 的 δ/√12 不同。

**CTE 的计算方法（2026-09-18 教授更换，取代两点割线法）**：先算应变 ε = ΔL/L₀，对温差 ΔT 作图；在拟合窗内做普通最小二乘线性拟合，斜率 m 就是 α。全部在 [exp_1/calc_cte.py](exp_1/calc_cte.py) 里：

- **零点**：ΔT 和 ΔL 都相对最靠近 `REF_TEMP` = 25 °C 的实测点计算，不插值（L₀ 是在室温下量的）。零点只影响曲线位置，不影响斜率。
- **拟合窗**：`FIT_T1`–`FIT_T2` = 100–200 °C，按**绝对温度**取所有落在窗内的实测点（每个样品 1200 个）。五个样品起始温度不同，按 T 取才能让它们拟合同一段温度。
- **误差（按约 95 % 置信度报告，2026-09-18 起）**：u(α) = √[(2SE_m)² + (α·Δ(L₀)/L₀)²]。
  - 拟合项乘 2：自由度 n − 2 = 1198，双侧 95 % 的 t 值为 1.96，取整为 2。
  - L₀ 项**不乘 2**：它是卡尺分辨率，按课程规定直接当作不确定度（用户明确要求保持不变）。
  - L₀ 项必须单独加：应变已经除以 L₀，卡尺误差对整条曲线是同一个缩放系数，拟合残差反映不出来。
  - 除样品 3 外，L₀ 项都占主导。

UNCERTAINTY PARAMETERS 的默认值：

| 参数 | 默认 | 依据 |
|---|---|---|
| `FIT_SE_SIGFIGS` | 1 | 回归算不出 SE 的有效位数，所以设定一个值；SE_m、SE_b 都用它 |
| `FIT_INTERVAL_FACTOR` | 2 | SE 的倍数（约 95 % 置信度），同时用于三处：u(α) 里的 2SE_m，以及报告用的 m ± 2SE_m、b ± 2SE_b。它是精确数，不改变位数。设为 1 即回到 1 倍 SE（样品 3 会变回 5.119 ± 0.007） |
| `L0_SIGMA`、`L0_N` | `"0"`、1 | 长度只量了一次 |
| `L0_INST` | `"1e-5"` m | 卡尺分辨率 0.01 mm（CSV） |

- 参数写成**字符串**，写出的位数就是有效数字（`"1e-5"` 为 1 位、`"1.0e-5"` 为 2 位），`"0"` 表示忽略该项。写成 float 会被拒绝。
- 两点法的单读数参数（ΔL、ΔT 的仪器不确定度、`DIFF_PROPAGATION`）已删除，单个读数的散布包含在 SE 里。
- **`Calculations.docx` 的 A-1 节写的还是两点法**（A6–A10），要由用户按新方法改写，**以脚本为准**。
- **OLS 的 SE 偏小**：窗内残差是强自相关的（lag-1 相关系数：样品 1–5 依次约 0.99 / 0.98 / 0.99 / 0.75 / 0.21），来源是 α 随温度变化带来的曲率。SE 公式假设残差独立，所以会低估斜率的真实不确定度。写报告讨论误差时可以引用。
- 实测的位移硬件步长 0.0515 nm 只记在「仪器分辨率（实测）」表里，不作为不确定度输入。

密度（[exp_1/calc_density.py](exp_1/calc_density.py)，文档 A11–A18）同样套 A14 的形式，默认 σ = 0、N = 1。仪器不确定度：m 取 `"1e-4"` g（天平分辨率），d 和 L₀ 都取 `"1e-3"` cm（卡尺 0.01 mm）。

CSV 读数的有效位数**按仪器分辨率定末位，不数 CSV 字符串的位数**（常量 `BALANCE_RESOLUTION`、`CALIPER_RESOLUTION`），用来补回电子表格丢掉的尾零。这组常量只决定读数的位数，与上面的不确定度参数分开设置。

噪声（A 类）和厂家「±a」规格的折算方式课程未作规定，报告里要写明所用假设。

## 全仓库约定：不确定度的有效数字与修约顺序

适用于本仓库所有「值 ± 不确定度」的报告：

1. **不确定度的有效位数按有效数字运算规则逐步算出**，算出几位保留几位，**最少 1 位**。不要固定取 1 位或 2 位。
   - 乘除取最少位数；加减对齐最粗的末位后重新数位数，可能变多或变少；平方、开方位数不变；测量次数 N 和指数是精确数。
   - 判定末位时，每一项先修约到自己的位数再看末位；加减的结果也先修约再数位数。
2. **中间量的数值全精度参与运算**，只记账位数，不逐步修约。**例外：两个读数之差**（ΔT_i = T_i − T_ref、ΔL_i = D_i − D_ref）按小数位规则取到两者中较粗的末位，读数按 7 位有效数字定末位（`calc_cte.reading_difference()`）。这条在改写成拟合法时曾被漏掉，2026-09-18 已恢复。它在拟合窗内基本只是一个常数平移，报告值不受影响。
3. **先修约不确定度，再修约测量值**：测量值对齐**修约后**不确定度的末位（0.0096 修约成 0.01 时，末位随之前移），并用定点格式保留尾零（25.60）。

拟合结果的位数：

- SE_m、SE_b 的位数由 `FIT_SE_SIGFIGS` 设定。
- α 的位数受 L₀ 的 3 位限制，因为拟合的是 ΔL/L₀。
- 图上的 m 对齐 2SE_m 的末位，α 对齐 u(α) 的末位；cte.dat 里的 b 对齐 2SE_b 的末位（b 不上图）。所以 m 和 α 是同一个数，但修约位数可能不同。样品 2 就是例子：m = 17.617 ± 0.007，而 α = 17.62 ± 0.02。因为 u(α) 包含 2SE_m，u(α) ≥ 2SE_m 恒成立，所以只要两者都取 1 位有效数字，α 的位数就不会多于 m。
- R² 的小数位由 `R2_DECIMALS` = 5 设定。

`SigFig` 类负责位数记账，`round_to_uncertainty()` 负责修约顺序。两者在 `calc_cte.py` 和 `calc_density.py` 里**各有一份相同的副本**（`calc_density.py` 的 `SigFig` 多一个 `from_reading()`），改其中一份时要同步另一份。

## 运行方式

```powershell
python exp_1\process.py          # 原始 txt -> processed_data/*.dat
python exp_1\calc_cte.py         # processed_data/sample_*.dat + 试样 CSV -> processed_data/cte.dat
python exp_1\plot_expansion.py   # 同样的输入 -> figures/*.svg（import calc_cte 现算，不读 cte.dat）
python exp_1\calc_density.py     # 试样 CSV -> processed_data/density.dat

python exp_4\process_metal.py    # metal/*.txt -> processed_data/metal/*.dat
python exp_4\plot_metal.py       # processed_data/metal/*.dat -> figures/metal/*.svg（import calc_offset_yield 现算偏移线，不读 offset_yield.dat）
python exp_4\calc_offset_yield.py  # processed_data/metal/sample_*-2.dat -> processed_data/metal/offset_yield.dat
python exp_4\calc_elongation.py    # exp_4_Data.xlsx + processed_data/metal/sample_*-2.dat -> processed_data/metal/elongation.dat
python exp_4\calc_toughness.py     # processed_data/metal/sample_*-2.dat -> processed_data/metal/toughness.dat
python exp_4\calc_modulus.py       # processed_data/metal/sample_*-1.dat -> processed_data/metal/modulus.dat
python exp_4\summarize_metal.py    # 上面全部 -> processed_data/metal/summary/sample_<n>_<材料>.dat

python exp_4\process_polymer.py          # polymer/*.txt -> processed_data/polymer/<run>.dat
python exp_4\calc_elongation_polymer.py  # exp_4_Data.xlsx + processed_data/polymer/*.dat -> processed_data/polymer/elongation.dat
python exp_4\calc_yield_point_polymer.py   # processed_data/polymer/*.dat -> processed_data/polymer/yield_point.dat（D638 屈服强度、拉伸强度）
python exp_4\calc_offset_yield_polymer.py  # processed_data/polymer/*.dat -> processed_data/polymer/offset_yield.dat（0.2 % 偏移法，只作对照）
python exp_4\plot_polymer.py             # processed_data/polymer/*.dat -> figures/polymer/*.svg（import calc_offset_yield_polymer 现算）
python exp_4\calc_toughness_polymer.py   # processed_data/polymer/*.dat -> processed_data/polymer/toughness.dat
python exp_4\summarize_polymer.py        # 上面全部 + exp_4_Data.xlsx -> processed_data/polymer/summary/<run>_<材料>_<速度>mm-min.dat
```

exp_1 的四个都可从任意目录运行。`process.py` 要先跑；`calc_cte.py` 和 `plot_expansion.py` 互不依赖运行顺序。exp_4 的十四个同样可从任意目录运行。金属部分 `process_metal.py` 要先跑，其余六个互不依赖（都 import 现算，不读彼此的输出文件），断裂点统一由 `process_metal.fracture_index()` 给出。聚合物部分同理：`process_polymer.py` 要先跑，其余六个互不依赖，断裂点（载荷归零处）由 `process_polymer.fracture_index()` 给出，断裂应力用的最后受载行由 `process_polymer.last_loaded_index()` 给出。

脚手架 `plot_line_scatter.py` 的 `CURVES["file"]` 是**相对当前工作目录**的路径，且它目前配置的是另一个 SAXS 课题的数据（`l_3.0/Iq-X-all.dat` 等），这些文件不在本工作区内，**直接运行它会因找不到文件而报错**——这是正常状态，它是待复制、待改配置的模板。

## plot_line_scatter.py 的结构与约定

全部配置都是模块级常量 + `CURVES` 列表，改图 = 改文件顶部的常量，不要为了改一张图去改函数体。四段式布局：GLOBAL SETTINGS → FINE TUNING（显示开关 / 背景 / 误差带样式）→ CURVE LIST → FUNCTIONS。`process.py` 沿用同一套布局。

几处**改动前必须知道、否则会悄悄破坏出图**的设计：

- **mathtext 字体链路**：`mathtext.fontset = "custom"` 把 `rm/it/bf/bfit` 全部映射到 `FONT`，`$q$` 才能和正文 Arial 同字形；`it` 故意映射成 `italic:bold`，因为 mathtext 不继承 `fontweight`。不要为了「简化」改回 `stix`。
- **`_mathtext.TruetypeFonts.get_xheight` 猴补丁**：用的是 matplotlib **私有模块**，已在 3.10 验证。带 PCLT 表的字体（Arial、Times New Roman）走老式 xHeight 公式，会让上标随 dpi 漂移并被顶到半空；补丁强制所有字体走实测分支。升级 matplotlib 后若此处报错，删掉这段即可出图，代价是上标重新偏高。
- **输出一式两份**：`OUTPUT_FILE` 只写 `.svg`，`make_plot` 会同时存 `.svg` 和 `.pdf`。**不要改成 EPS**——PostScript 不支持透明度，半透明的 ±1σ 误差带会被压成不透明色块盖住曲线（2026-08-30 已因此从 EPS 改到 PDF）。
  - 这是脚手架的做法。三个实验出图脚本（`exp_1/plot_expansion.py`、`exp_4/plot_metal.py`、`exp_4/plot_polymer.py`）2026-12-07 起只写 SVG：用户要求删掉全部 PDF 图，格式由各自的 `OUTPUT_FORMATS = ("svg",)` 控制，需要 PDF 时加回 `"pdf"`。
  - 当时删了 27 个图的 PDF，只留下 `exp_1/figures/strain_vs_temperature_difference_sample_1.pdf`：[cte_fit_sample_1.tex](exp_1/latex/cte_fit_sample_1.tex) 第 433 行 `\includegraphics` 用它，删掉后这份 LaTeX 就编译不了。它不再随脚本更新。
- **zorder 分层**：填充 1 < 误差带上下界 1.5 < 主曲线 2（matplotlib 默认）< spine 2.5。主曲线线宽 6.0 而边框 5.0，所以主曲线**不能**抬到 3，否则会盖掉边框。
- **`resolve_std_col` 用 `is None` / `== "auto"` 判断，不能用真值判断**：`"std_col": 0` 是合法列号但 falsy。
- **`std_col: "auto"` = `y_col + 1`**，只对「均值、标准差交错排列」的文件成立。对没有 std 列的文件写 `"auto"` 不会报错，但画出来的带是错的。

出图风格（改动会破坏与课题组其它图的一致性）：10×10 英寸、`set_box_aspect(1)` 正方形绘图区、四边朝内刻度、spine 线宽 5.0、标题/轴名 30pt、刻度 28pt、图例 26pt，全部加粗；图例距边框 = 1.5 × 主刻度长度（用 `ScaledTranslation` 实现，改刻度长度时这个间距会自动跟随）。（exp_1 的应变图把拟合结果放在标题位置，所以图片高于 10 in，但绘图区大小不变，见「exp_1/figures/ 与线性拟合标注」。）

## ⚠ 现役数据是 `Revised - sample N.txt`

`data/` 下有**两批**数据，`process.py` 当前用的是 **revised 那批**：

| | `Revised - sample 1..5.txt`（现役） | `20260827 - sample *.txt`（作废） |
|---|---|---|
| 状态 | 教授提供的修正数据，**可用于 CTE 分析** | 探头故障，记录的是仪器基线 |
| 日期 / 操作者 | 2022-09-13/14，Szewczyk | 2026-08-31，Lorenzo |
| 通道数（`Nsig`） | **3**（Time / Temperature / Dimension Change） | 5（多 Force、Purge） |
| 数据段标记 | 有 **`StartOfData`** 行（位置 42 或 43，不固定） | 无标记，48 行头 + 1 空行 |
| `Size`（试样长度） | **已录入**，如 9.89420 mm | `0.000000 mm` |
| 方法 | Force 0.02 / 0.10 N，10 °C/min 到 325 °C | Force 0.02 N，15 °C/min 到 300 °C |
| 起始温度 | −30 ~ −3.4 °C（各样品差 27 °C） | 23 ~ 30 °C |
| 样品 4 | **单文件**，不用拼接 | 两段，需按温度拼接 |
| 实测 α | 25.61 / 17.62 / 5.12 / 4.690 / 3.609 ✓（拟合法；Δα 见「试样数据与当前结果」） | 全部 ~0.45 ✗ |

作废那批仍留在 `data/`，把 `process.py` 的 `SAMPLES` 换回文件名即可重新处理（`SAMPLES` 上方的注释里写了原来的条目）。

`process.py` 同时支持两种格式：`find_data_start()` 优先用 `StartOfData` 标记、否则回退到「整行都能 `float()`」的启发式；通道数由数据本身决定，`OUTPUT_COLUMNS = None` 表示原样输出全部通道再加派生的 Expansion 列。**Time / Temperature / Dimension Change 在两种格式里都是 0 / 1 / 2 通道**，所以下游代码不受影响。

## exp_1/data/ 的数据格式（要重新解析原始 txt 时必读）

日常出图请直接用 `processed_data/` 里的 `.dat`，下面这些坑 `process.py` 已经处理过了。TMA Q400 导出的 `.txt` 直接 `np.loadtxt(f, comments="#")` 一定失败：

1. **编码是 UTF-16LE 带 BOM**，不是 UTF-8。本机 locale 是 GBK，不传 `encoding` 会报 `UnicodeDecodeError: 'gbk' codec can't decode byte 0xff`。必须 `encoding="utf-16"`。
2. **48 行仪器头部不以 `#` 开头**（六个文件一致，之后跟一个空行，数据从第 50 行起），`comments="#"` 跳不掉。
3. **头部里有 7 行恰好也是 5 个空白字段**（`Xcomment Gas1: Nitrogen 150.0 ml/min`、`TempRange 50.09 to 300.31 °C`、`Sig5 Sample Purge Flow (mL/min)`、`OrgMethod 1: Force 0.02 N`、`InstCalDate` ×4、`File` / `OrgFile`）。所以「找第一行有 5 个字段的行」会停在第 18 行读出垃圾——**必须同时要求这 5 个字段全都能 `float()`**，见 `process.py` 的 `find_data_start()`。
4. 数据区是空白分隔的 5 列，数值有 `.003600000`（省略前导 0）和 `9.00000E-4`（科学计数法）两种写法，float 都能解析。

## exp_1/data/raw/ 的原生二进制格式（.001 / .002）

`data/raw/` 下是 TA 的**原生文件**（sample 2–5，sample 1 没有）。它们**不是加密的**，只是专有二进制，已完全解出，`process.py` 的 `read_tma_raw()` 能直接读：

- 前半段是与 `.txt` **完全相同**的 UTF-16LE 文本头。
- 头部以 `CR LF` + `0x000C` 标记结束，再跟 1 个字节的通道数（`0x05`），之后才是数据。本批文件的数据起点都在偏移 **2629**，但代码是靠搜索标记定位的，不要硬编码。
- 数据是**小端 float32、行主序、每行 5 个通道**，顺序与 `Sig1`–`Sig5` 一致。
- 文件末尾有一个**终止哨兵块**：先是一行时间倒退的 `-100, 20, 0, 0, 0`，后面跟未初始化的垃圾字节。必须按「时间不再严格递增」截断，截断后行数与 `.txt` 完全一致。

`read_tma()` 按扩展名自动分派，所以 `SAMPLES` 里写 `.txt` 还是 `raw/....001` 都可以。

**两种来源解出的数据是同一份**：逐通道最大差异为 时间 6.6e-06 min、温度 9.4e-05 °C、位移 8.8e-04 µm、力 6e-10 N、气流 7e-05 mL/min —— 全部是 float32 的 7 位有效数字写成文本时的舍入，不是不同的数据。用原生文件重算 α 得 0.444 / 0.448 / 0.449 / 0.450，与 `.txt` 一致。

**所以下文「试样数据与一处重大异常」那节讲的问题与导出环节无关，出在测量本身。**

## 五路信号的含义（`.txt` 与 `.00X` 相同，来自头部的 `Sig1`–`Sig5`）

| 列 | 含义 |
|---|---|
| 0 | Time (min) |
| 1 | Temperature (°C) |
| 2 | Dimension Change (µm) |
| 3 | Force (N) |
| 4 | Sample Purge Flow (mL/min) |

实验条件（头部 `OrgMethod`）：Force 0.02 N，15.00 °C/min 升温至 300 °C，Macroexpansion 探头，氮气 150 mL/min。典型分析是画第 1 列（温度）对第 2 列（尺寸变化），从斜率变化定 CTE / Tg。

第 3 列 Force 在所有文件所有行恒为 0.005 N（是头部的 `InitForce` 座载，不是方法里的 0.02 N），第 4 列 Purge 恒为 ~150 mL/min —— 两条都是「死」通道。唯一的例外是 `sample 4-1.txt` 末尾 41 行 Purge 塌到 0，那正是外力干扰的物证。

四个完整样品（1/2/3/5）的量级，可用来判断新处理结果是否合理：T 从 ~23–30 °C 升到 ~296.3 °C，历时 18.0–18.4 min，ΔD = 1.159–1.180 µm。

## exp_1/processed_data/ 的输出格式

`processed_data/*.dat` 由 `process.py` 生成：纯 ASCII、LF 换行、`#` 溯源头（含运行时间、RunSerial、操作者、方法段、`Size`、源文件），最后是原样保留的全部通道 + 一列派生的 Expansion。重跑 `process.py` 会原样覆盖，不要手改这些文件。

**当前（revised 数据）的列布局 —— 出图时用这个：**

| 列 | 含义 |
|---|---|
| 0 | Time (min) |
| 1 | Temperature (C) |
| 2 | Dimension Change (um) |
| **3** | **Expansion (um)** —— 派生列 |

换回作废那批数据时会变成 6 列（多 Force、Purge），Expansion 落在第 5 列。**每个 `.dat` 的 `#` 头里都逐列写明了含义，改 `y_col` 前先看一眼。**

Expansion = Dimension Change 减去参考点的值，参考点由 `EXPANSION_REF_TEMP` 控制（`None` = 各自第一行，即升温起点）。注意 revised 数据各样品的**起始温度相差 27 °C**（−30 ~ −3.4 °C）。`calc_cte.py` 和 `plot_expansion.py` **不读 Expansion 列**：它们直接读 Dimension Change（col 2），自己按 `calc_cte.REF_TEMP` 归零，所以改 `EXPANSION_REF_TEMP` 不影响 CTE 和图。

### cte.dat（由 calc_cte.py 生成）

每个样品一行，共 22 列，纯 ASCII、LF 换行、全是数字，`np.loadtxt(..., comments="#")` 可直接读。`#` 头里写明了方法、公式、全部参数（原字符串及其有效位数）和逐列含义。

- col 1–5：T_ref（最靠近 25 °C 的实测点）、L₀、窗内首末点温度、窗内点数。
- col 6–14：m、SE_m、b、SE_b、R²、Δ(L₀)、c_L0 = −α·Δ(L₀)/L₀、u(α) = √[(2SE_m)² + c_L0²]，**数值未修约**；以及 u(α) 的有效位数。
- col 15–19：m、2SE_m、b、2SE_b、R² 的报告字符串（修约后）。图上只用 m、2SE_m、R²，b 和 2SE_b 只留在 dat 里。
- col 20–21：报告值 α 和 u(α)。

图上的数字就是这几列的字符串（负号换成 Unicode 减号）。`process.py` 不会动这个文件；改完参数后重跑 `calc_cte.py` 即覆盖。

### density.dat（由 calc_density.py 生成）

文件约定与 `cte.dat` 相同：每个样品一行，共 15 列，纯 ASCII、LF 换行、全是数字，`#` 头里写明公式、参数和逐列含义。

- col 1–3：m (g)、d (cm)、L₀ (cm)，末位对齐仪器分辨率（样品 4 写作 `1.3650`）。
- col 4–11：Δm、Δd、Δ(L₀)、三个带符号的 A17 分量、ρ、Δρ，**数值未修约**。
- col 12：Δρ 的有效位数；col 13–14：修约后的报告值 ρ 和 Δρ。

只依赖试样 CSV，不需要先跑 `process.py`。

## 样品 4 的拼接（仅作废那批需要）

revised 数据里样品 4 是单文件，不走拼接。下面这段只在把 `SAMPLES` 换回 `20260827` 那批时才生效。

`sample 4-1.txt`（`Run 1`）被外力打断，`sample 4-2.txt`（`Run 2`）用**同一套方法整段重跑**，时钟从 0 重新计、温度从炉子回冷后的 129.27 °C 重新升。两段在 **129.27–201.32 °C 重叠 72 °C**，且重叠区尺寸变化残差 RMS 仅 0.0005 µm（LVDT 量化台阶是 0.004 µm）—— 探头没被复位，**不需要基线平移**。

因此 `process.py` **按温度拼、不按时间拼**：4-1 只留 T < 129.2684 °C 的 850 行，其余 1367 行全部交给 4-2，共 2217 行。按时间拼会让温度从 201 °C 倒回 129 °C、同一段温度走两遍。4-1 末尾的断气段落在被丢弃的重叠区内，自动排除。拼出来的 Time 列是重建的「等效连续升温时间」，**请以温度而非时间作自变量**。`EXPORT_RAW_SEGMENTS` 会把未拼接的两段也各导一份，供核对。

## exp_1/figures/ 与线性拟合标注

[exp_1/plot_expansion.py](exp_1/plot_expansion.py) 由脚手架复制而来，画应变 (μm/m) 对温差 (°C)，输出 `strain_vs_temperature_difference_sample_<n>.svg`（2026-12-07 起不再写 PDF，样品 1 的旧 PDF 留给 LaTeX，见上「输出一式两份」）。它不读文件列，而是 `import calc_cte`，每条曲线调用 `calc_cte.compute_sample()`，曲线、拟合窗和全部数字都来自这一个函数，所以**图和 cte.dat 必然一致**。L₀ 也由 `calc_cte.read_specimen_lengths()` 从 CSV 读，脚本里不再硬编码。

除配置外，它比脚手架多三项功能，都由顶部常量控制：

- `ONE_FIGURE_PER_CURVE` —— 每条曲线单独出一张图，文件名为 `<OUTPUT_FILE 主干>_<label 转小写下划线>.svg`。
- `LEGEND_LOC` —— 图例位置（脚手架里写死在右上角）。曲线从左下升向右上，所以这里用 `"lower right"`。
- `SHOW_FIT_ANNOTATION` + `FIT_*` —— 拟合标注：
  - 浅灰阴影标出拟合窗，zorder 1，在曲线下方；
  - 窗内画黑色虚线拟合线，zorder 2.2，压在曲线上、边框下，图例里显示为 `FIT_LEGEND_LABEL`；
  - 三行文字：m ± 2SE_m、R²、α ± u(α)。
    - **截距 b 不上图**（用户要求，2026-09-25），由 `FIT_SHOW_INTERCEPT` 控制，默认 False；设为 True 会在 m 下面加一行 b ± 2SE_b。b 仍用于画拟合线。
    - m 行末尾标注「(m ± 2SE_m)」，由 `FIT_SHOW_INTERVAL_LABEL` 控制。不单独列 SE_m（用户要求）。
    - 数字逐字取自 calc_cte 的报告字符串，负号换成 Unicode 减号；符号用 mathtext 斜体。
  - **文字块放在绘图区上方、取代标题**（`FIT_TEXT_LOC = "above"`，28 pt，与刻度同号，用户要求加大字号）。
    - 放在绘图区内（`"inside"`）最多只能用 22 pt：实测 24 pt 起五个样品都会压到曲线。
    - 实现上：先带着标题做 `tight_layout`，让绘图区保持标准的 8.09 in；再清掉标题，文字块不参与布局（`set_in_layout(False)`），保存时用 `bbox_extra_artists` 把它纳入。
    - 因此图片为约 9.9 × 10.8 in（三行文字时），绘图区大小与其他图一致。

**图上不标端点值**（原先 ASTM 割线法标的 T₁、T₂、L₁、L₂、ΔT、ΔL 都已去掉），这是用户的要求。改字号或位置后要检查：文字块、阴影、图例互不遮挡，也不超出图框；`"above"` 模式下还要检查文字块宽度不超过绘图区（当前为 0.86–0.94 倍）。

旧的 `expansion_vs_temperature_*` 图对应已被取代的两点法，已删除。`figures/` 里的 `CTE_combined.png/.svg` 不是这些脚本生成的，不要动它们。

### 仪器分辨率（实测）

两批数据来自同一台仪器（`InstSerial 0400-0384`，固件 `V22.5 Build 31`）。「分辨率」是四个不同的量，不要混用：

| 量 | 位移 | 温度 |
|---|---|---|
| 导出文本步长（由 7 位有效数字决定） | 1e-5 µm（10–99 µm）、1e-6 µm（1–9.99 µm） | 1e-4 °C（≥100 °C）、1e-5 °C（10–99 °C） |
| **数字化步长**（读数落在等间距格点上） | **0.05147 nm**，五个样品完全一致 | 扫到 2e-5 °C 仍无格点 |
| 单点噪声 σ（二阶差分估计） | 4.5–5.4 nm（3σ ≈ 13–16 nm） | 0.0054–0.0059 °C |
| 相邻采样点的推进量（0.5 s/点） | 0.005–0.021 µm，随材料变 | 0.083 °C（10 °C/min × 0.5 s） |
| TA 标称（[Q400 规格](https://www.tainstruments.com.cn/q400/?lang=en)） | 位移分辨率 <0.5 nm、灵敏度 15 nm、测量精度 ±0.1% | 温度精度 ±1 °C |

格点检测方法：对二阶差分 d2 算 |mean(exp(2πi·d2/q))|。在 q = 51.47 pm 处相干度 0.74–0.90（随机水平 0.02–0.04），1.5q / 2q / 3q 均回落到随机水平，说明它是基本步长；重复读数计数也吻合（实测 1/2/6/9/11 次，按该格点预测 1.0/1.8/9.7/9.6/10.9 次，无格点只该有 0.2–0.9 次）。

两点要知道：位移导出值在 10–99 µm 时的第 5 位小数、1–9.99 µm 时的最后两位，**细于 0.05 nm 的硬件步长**；温度导出到 1e-4 °C，但标称精度是 ±1 °C。cte.dat 里的温度读数仍按 7 位有效数字写。

作废批次（2026-08-31）的位移以平均 **4.34 nm** 的离散台阶跳变（相邻读数只出现 0 或 3–6 nm 的变化，从不出现 1–2 nm），比 revised 批次粗约 84 倍，且台阶间距不完全均匀。

## exp_1 的试样数据与当前结果

`data/MSE 2010 Lab 1 08_31_26 - Sheet1.csv` 记录了试样尺寸与质量。仪器分辨率：**卡尺 0.01 mm、天平 0.0001 g**，引用这些数值时保留原有小数位，不要自行凑整。

| Sample | d (mm) | L₀ (mm) | m (g) | **ρ ± Δρ** (g/cm³) | 材料 | **实测 α ± Δα** | 文献 α |
|---|---|---|---|---|---|---|---|
| 1 | 3.15 | 9.89 | 0.2181 | **2.83 ± 0.02** | Al alloy | **25.61 ± 0.03** | 22–25 |
| 2 | 3.18 | 9.99 | 0.6286 | **7.92 ± 0.05** | stainless steel | **17.62 ± 0.02** | 17.3 |
| 3 | 2.95 | 9.91 | 0.5518 | **8.15 ± 0.06** | kovar | **5.12 ± 0.01** | 5.5 |
| 4 | 3.01 | 9.96 | 1.3650 | **19.3 ± 0.1** | tungsten | **4.690 ± 0.005** | 4.5 |
| 5 | 3.03 | 9.98 | 0.1631 | **2.27 ± 0.02** | glass | **3.609 ± 0.004** | 3.3（硼硅） |

说明：
- α 单位 μm/(m·°C)。用 revised 数据和 `calc_cte.py` 的默认参数算得，方法是 100–200 °C 窗内应变对温差的线性拟合，零点取 25 °C。
- 旧的两点割线法结果为 25.60 / 17.63 / 5.129 / 4.707 / 3.613，已被取代。
- ρ 由 `calc_density.py` 的默认参数算得。
- Δα、Δρ 按有效数字规则都是 1 位。
- Δρ 主要来自直径项：d 以平方进入分母，而且本身只有 3 mm 左右。

**CSV 会丢掉尾零**：样品 4 的质量在 CSV 里是 `1.365`，天平实际读数是 1.3650 g。按分辨率补回位数，不要照抄 CSV 字符串的位数。

**L₀ 必须用卡尺值，不要用仪器头部的 `Size` 字段。** `Size` 写成 9.89420 这种 5 位小数只是软件的存储格式，实际是游标卡尺量的，分辨率 0.01 mm，所以 **L₀ 只有 3 位有效数字**，α 的有效位数也因此受限。在 u(α)² 里，L₀ 项依次占 75 / 85 / 21 / 83 / 91 %（样品 1–5）。样品 3 的 2SE_m 较大，所以拟合项占主导。

**读这个 CSV 要用 `csv.reader` 按列号取值。** 表头第 0 列和第 10 列都是空列名，`csv.DictReader` 会让后者覆盖前者，`row[""]` 读到的是空列。

密度与 α 两条独立证据都支持这五种材料的判定。样品 5 的 α = 3.61 说明是**硼硅玻璃**（3.3），不是钠钙玻璃（~9）。

## 作废数据的异常记录（历史，供报告讨论用）

下面这节讲的是 `20260827` 那批作废数据。教授已确认数据有问题并初步定位为**探头故障**，据此提供了 revised 数据。分析过程保留在这里，写报告讨论误差来源时可以引用。

**⚠ 该批 TMA 数据与试样对不上：**

密度清清楚楚地证实五个试样是五种不同材料（钨 19.260 对文献 19.25、不锈钢 7.923 对 7.90，全都吻合）。但五条 TMA 曲线的 ΔL 只在 0.4446–0.4488 µm 之间，**离散度 0.9%**；而这五种材料按文献 CTE 应产生 4.48–22.75 µm，**离散度 155%**。实测 α 全部落在 ~0.45 μm/(m·°C)，比文献值低 **10–51 倍**。

### 诊断（已查 TA 官方文档核实）

TMA 的探头与样品台**都是熔融石英**，设计上二者膨胀相互抵消，位移传感器的输出才等于样品的膨胀。探头没真正压在样品上时，剩下的就是石英件之间的残差，即仪器基线。

**最决定性的数字**：TA 应用笔记 TA418 给出 TMA 基线漂移为 **1 µm（0–500 °C 典型 0.5 µm）**，并要求实测尺寸变化 **> 5 µm** 才可靠。本批数据全程（23→296 °C）只有 **1.159–1.180 µm**，仅为漂移指标的 1.2 倍——整条曲线就是仪器漂移，里面没有样品信号。

五个试样本该给出 62.1 / 47.2 / 14.9 / 12.2 / 24.5 µm（依次为样品 1–5），是实测值的 **10–53 倍**，且全部超过 TA418 的 5 µm 门槛 2–12 倍，所以**试样厚度不是原因**。反推：0.448 µm/100 °C 若来自熔融石英（α = 0.55 ppm/°C）对应 8.1 mm 石英，与 9.9 mm 的试样高度同量级。

**结论（教授已核实）：探头故障。** 学生确认样品当时确实放好、探头也确实落在样品上，且开跑时弹出过一条探头相关警告（当时判断可忽略）。教授调查后初步定位为探头问题，并提供了 revised 数据。

其余已查实的事实：

- **操作时跳过了 Zero Length 和 Measure Length**，所以六个文件的 `Size` 全是 `0.000000 mm`。但这两步的缺失**在算术上不影响 ΔL**：漏归零只是给 Dimension Change 加了个常数偏移（3423.6 µm），差值不变；`Size` 只影响软件派生的百分比 / 应变，不影响原始 µm 通道。真正的疑点是 Zero Length 还负责建立探头**位置基准**，缺了它探头可能落在 LVDT 有效窗口之外。
- **Force 通道是指令回读，不是测量值。** Q400 用非接触力马达按数字指令出力（0.001–1 N），机器上没有测力元件；该通道在 11518 行里方差**严格为零**（作对照，真实测量的吹扫气流量有 553 个不同取值）。所以「方法段写 0.02 N 而通道恒为 0.005 N」只说明软件的力设定停在预载值，**不能证明马达没出力**。也因为力从不被测量，数据无法反映探头当时是否真的压在样品上。
- sample 1 的原始文件名是 `20260827 - test.003`，且 `raw/` 里没有 sample 1。

参考：[TA418](https://www.tainstruments.com/pdf/literature/TA418.pdf)、[TA TMA 技术资料](https://www.tainstruments.com/wp-content/uploads/TMA.pdf)、[TA 2940 TMA Operating Instructions](http://faculty.olin.edu/~jstolk/matsci/Operating%20Instructions/TMA%20Operating%20Instructions.pdf)、[AZoM: Measurement of Thermal Expansion with TMA](https://www.azom.com/article.aspx?ArticleID=21969)

## exp_4/metal/ 的拉伸数据

三个钢试样，每个加载两次，各存一个文件：

| 样品 | 材料（`sample_list.txt`） | A₀ (mm²) | 标距 L₀ (mm) |
|---|---|---|---|
| 1 | cold-rolled AISI 1018 steel | 28.24 | 50.9 |
| 2 | annealed (hot-worked) ASTM A-36 steel | 28.31 | 48.99 |
| 3 | quenched AISI 1095 steel | 28.21 | 50.16 |

- **`sample_<n>-1.txt`**：比例系数 1.5 kN/V、0.15 mm/V，加载到约 8.1 kN（约 286 MPa，低于三个样品的屈服应力）后横梁停住，保持 7–40 s，载荷松弛 0.02–0.05 kN。
- **`sample_<n>-2.txt`**：从零载荷重新加载到断裂，比例系数按样品不同（见 `.dat` 头部）。两个文件头部的 A₀、L₀ 完全相同，是同一根试样。

**文件格式**（`process_metal.py` 已处理）：ASCII、CRLF；6 行头部依次为运行名、列名、比例系数（unit/V）、截面积 / 标距，以 `END OF HEADER**` 行结束；之后是 Tab 分隔的 4 列：Itteration、时钟时间、Load (kN)、Displacement (mm)。列名写的是 `Time (mm:ss.ms)`，实际是 `h:mm:ss.sss` 的时钟读数，每 0.2 s 一行。`polymer/` 下的文件是同一种格式。

处理时要知道的事实：

- **第一行读数是零点偏置。** 六个文件第一行的位移除以位移比例系数都是 0.088 V；载荷除以载荷比例系数为 0.018–0.034 V，且断裂后载荷回到起始值 ±0.035 kN 以内。所以应变、应力都相对第一行计算（载荷是否扣除由 `ZERO_LOAD` 控制，默认扣除）。
- **位移是横梁位移，不是引伸计读数。** 位移速率在每个阶段都恒为横梁设定速度（`-1` 为 0.50 mm/min，`-2` 为 2.0 mm/min），载荷为零的夹具间隙段和断裂之后也一样。线性段的表观斜率只有 38.6–57.6 GPa（钢约 200 GPa），且随载荷升高而变大（夹具逐渐压实）。按 E = 200 GPa 反推，三次 `-1` 的加载链柔度一致，为 0.034–0.037 mm/kN（约 27–30 kN/mm，试样标距段约 111–116 kN/mm），横梁行程只有约 20 % 落在标距段上。所以这批数据得不到真实的弹性模量（反推的柔度是假设了 E 才得到的，不能再拿来求 E）；强度值（σ = F/A₀）不受影响。
- **两端的平台段（教授要求处理；用户 2026-11-30 定的做法）：**
  - **断裂之后：删掉。** `process_metal.py` 按 ASTM E8/E8M-21 §7.11.3.3 截在载荷骤降前最后一行（`TRIM_AFTER_FRACTURE`、`FRACTURE_DROP_FRAC` = 0.05、`FRACTURE_FORCE_FRAC` = 0.10）。
    - 骤降判据为单步下降超过最大载荷的 5 %；没有骤降时按 §7.11.3.4 用 10 % 规则。
    - 三次 `-2` 的骤降为 6.7 / 8.8 / 54.6 kN，峰值到骤降之间单步最大降幅不超过 0.05 kN，阈值取多少不影响截点。
    - 截后曲线终于 433.9 / 352.4 / 1935.5 MPa（12.535 / 25.546 / 6.413 %），各删 27 / 42 / 42 行；`-1` 没有断裂，全部保留。
    - 原始 `.txt` 仍有这些行；`.dat` 头部记录了截点和断裂后零载荷读数的均值（零点核对）。
  - **开始之前：全部保留。** O' 即 ASTM E8 附录 X5.9 / Fig. X5.1d 的 O'：弹性线外推到零应力的交点（`-2` 为 `offset_yield.dat` 的 e₀，`-1` 为 `modulus.dat` 的 O'）。
    - 2026-11-30 用户先定为“只在图上标出 O'，坐标轴不平移”。
    - **2026-12-01 按教授要求改为平移**：图上的应变一律从 O' 量起（e − e₀），O' 在应变 0 处，O' 之前记录的数据画成负应变，并从原点沿弹性线画外推段接到拟合窗起点（用户手绘示意图即此）。实现见下面“exp_4/figures/metal/”一节。
    - `.dat` 文件不变，仍以第一行为零；平移只发生在出图时。
    - **不要再提议删除这段**：用户明确决定保留开头的全部原始数据。
    - 这段不是严格的零载荷：横梁一动，应力就有 0.2–0.9 MPa（摩擦），局部斜率从 0 连续升到弹性斜率，没有明确拐点。所以按噪声（k·σ）只能删掉原点的静止行；按峰值百分比又会让 3-2 截进 toe。
- 样品 2（A-36）在应变 1.2–2.9 % 有屈服平台（401–407 MPa），是退火低碳钢的正常现象。

### exp_4/processed_data/metal/*.dat

每次加载一个文件 `sample_<n>-<k>.dat`，纯 ASCII、LF 换行，`#` 头里写明材料、源文件、比例系数、A₀、L₀、零点读数和断裂截点。第 1、2 列与源文件逐值相同（已核对）。`-2` 的 `.dat` 结束于断裂点，开头的平台保留。

| 列 | 含义 |
|---|---|
| 0 | Time (s)，相对第一行 |
| 1 | Load (kN)，原样 |
| 2 | Displacement (mm)，原样 |
| 3 | Engineering Strain (%) = (D − D₀)/L₀ × 100 |
| 4 | Engineering Stress (MPa) = (F − F₀)/A₀ × 1000 |

### 0.2 % 偏移法屈服强度（calc_offset_yield.py → offset_yield.dat）

- **方法**：在上升段取峰值应力的 `FIT_LOW`–`FIT_HIGH`（默认 20–50 %），最小二乘拟合弹性线 σ = m·e + b。
  - 弹性线与零应力的交点 e₀ = −b/m 就是 O'（ASTM E8 附录 X5.9 / Fig. X5.1d），相当于 toe 补偿。
  - **以 O' 为应变零点**（用户 2026-11-30 要求）：第 2c 步 `strain_from_origin()` 把应变改为从 O' 量起，ε = e − e₀。
  - 偏移线为 σ = m·(ε − 0.2)，即 `offset_line(strain_o, m)`，只接受从 O' 量起的应变。它与曲线的第一个交点（相邻两行之间线性插值）就是 σ_y，交点应变 ε_y 也从 O' 量起。
  - 改成显式以 O' 为零点后，σ_y 与之前逐位相同（之前的偏移线 m·(e − 0.2) + b 本来就过 O' + 0.2 %），ε_y 等于旧的 e_y − e₀。截掉断裂后的行，屈服结果同样逐位不变（已核对）。
- **只算 `-2`**：`-1` 停在约 286 MPa，低于屈服，与偏移线不相交。
- **当前结果**：
  - σ_y：1-2 为 538 MPa，2-2 为 404 MPa，3-2 为 1730 MPa（未修约 538.04 / 403.95 / 1732.06）。报告值取 3 位有效数字（`STRESS_SIGFIGS` = 3，教授 2026-12-07 定；原为按 A₀ 的 4 位）。
  - 从 O' 量起的屈服应变 ε_y：1.272 / 1.020 / 3.208 %。这是横梁应变，含机架柔度，不是试样的真实应变。
- **结果对拟合窗敏感**，因为横梁应变的表观斜率随载荷变化（见上）。窗口取 10–40 / 20–50 / 30–60 % 时：
  - 1-2 依次为 543.9 / 538.0 / 535.7 MPa；
  - 3-2 依次为 1765.7 / 1732.1 / 1721.5 MPa；
  - 2-2 的交点落在屈服平台上（之前有上屈服点），只变 0.5 MPa。
- 这个范围写在 `offset_yield.dat` 的第 13、14 列，**不是不确定度**。要不要据此给 ± 并决定修约位数，课程没规定，由用户决定。
- `offset_yield.dat` 共 16 列，`#` 头写明了方法、参数和逐列含义。第 10 列 e₀ 是 O' 在记录应变轴（以第一行为零）上的位置，第 11 列 ε_y 从 O' 量起（2026-11-30 起；之前是记录轴上的 e_y）。`plot_metal.py` 画偏移线时，在 O' 轴上算端点，再加 e₀ 放回图的记录应变轴。
- 模块 docstring 按用户要求写了 0.2 % 偏移法的完整说明、示意图和「步骤 ↔ 函数」对照表，改动函数时要同步更新。

### 延伸率 %EL（calc_elongation.py → elongation.dat）

`exp_4_Data.xlsx`（Sheet1）里金属部分的布局：
- 第 2 行为样品 2（“2 Black Hot Rolled”），第 3 行为样品 1（“1 White Cold Rolled”），第 4 行为样品 3（“Quenched”）。
- B–D 列：直径；I–K 列：标距；N–P 列：试验前总长，各三次读数。R 列：断后总长。
- 表里由直径算出的截面积和平均标距，就是 DAQ 头部的 A₀、L₀（28.24 / 28.31 / 28.21 mm²，50.9 / 48.99 / 50.16 mm）。
- **金属没有记录断后标距**（聚合物有），所以实测路线只能用总长：%EL_meas = (断后总长 − 试验前总长) / L₀，等于把全部永久伸长都算在标距内。
- **R5、R6（101.35、101.44）没有标签**，位于样品 3 的 R4（101.96）正下方，脚本把它们当作样品 3 断后总长的重复读数，取三次平均。表里自带的 S4 只用了 R4。这个归属**待用户确认**：只用 R4 时样品 3 的 %EL_meas 为 3.63 %，三次平均为 2.88 %。三次读数的标准差 0.33 mm，断口是脆断，对接困难。
- 单元格位置写死在 `SAMPLE_CELLS` 里，并先核对 A 列标签，防止行被挪动后读错样品。读的是原始读数，不读表里的平均值。

曲线路线：取断裂点 (e_f, σ_f)，即骤降前最后一行，沿弹性斜率 m 卸载到零应力，再从 O' 量起，得 %EL_curve = e_f − e₀ − σ_f/m。m 和 e₀ 都来自 `calc_offset_yield` 第 2 步。
- 两条路线的分母都是 L₀，量的都是“试样的全部永久伸长”：曲线这边是 toe 之后横梁的永久位移，m 是表观斜率，σ_f/m 把试样和机架的弹性回复一起扣掉。所以两者可以直接比较。
- 对应的 E8 条文：§7.11.2 断后伸长（对接断口量标距，只含塑性）；§7.11.3 断裂时伸长（含弹性和塑性，突然断裂取骤降前一点）。
  - Note 44：手工对接测得的断后伸长与引伸计测得的断裂时伸长可能不同，因为断口对接不精确。
  - Note 45：试样颈缩后，要扣除弹性应变需知道沿长度的应变分布，超出该标准范围。所以 σ_f/m 的扣法是近似。

当前结果：

| 样品 | %EL_meas | %EL_curve | 差（mm / 百分点） |
|---|---|---|---|
| 1 | 11.70 % | 11.46 % | +0.124 / +0.24 |
| 2 | 24.84 % | 24.64 % | +0.098 / +0.20 |
| 3 | 2.88 %（三次平均） | 2.62 % | +0.129 / +0.26 |

- 断裂时伸长（从 O' 起、含弹性）：12.32 / 25.35 / 5.98 %。样品 3 的弹性部分占 3.36 %，因为它在 1936 MPa 断裂。
- 实测值系统性地大约 0.1 mm，与读数散布同量级：样品 1 试验前总长三次读数相差 0.22 mm，样品 3 断后三次读数相差 0.61 mm。符合 Note 44 说的对接误差。
- 若曲线改从记录轴零点量起（不扣 O'），样品 1、2 与实测几乎重合（差 0.02 mm 以内），但样品 3 不成立，所以只能算巧合，不能据此说明 toe 是试样的伸长。
- **用户 2026-12-01 的决定**：报告的 ductility 用实测 %EL（11.7 / 24.84 / 2.88 %），曲线路线只作交叉验证；图上**不画**断裂点的弹性卸载线。

### 韧性 U_T（calc_toughness.py → toughness.dat）

- **定义**：U_T = ∫σ dε，对 `-2` 整条记录从第一行积到断裂点（`fracture_index()`）。σ 用 MPa、ε 用小数，所以单位是 MJ/m³。用梯形积分。
- **当前结果**：68.24 / 122.18 / 81.89 MJ/m³。
- **两项核对**（都写在 `toughness.dat` 里）：
  - Simpson 积分与梯形相差 ≤ 0.08 %（样品 2 最大，屈服平台上有锯齿）；
  - O' 左边的 toe 只占 ≤ 0.09 %，所以从第一行积分还是从 O' 积分没有区别。
- **横梁应变会把机架储存的弹性能算进面积**：估计值为 ½σ_f²(1/(100m) − 1/E_REF)，E_REF = 200 GPa 是文献值，只作估计，不进入 U_T。三个样品依次为 1.41 / 0.95 / **23.16** MJ/m³，占 2.1 / 0.8 / **28.3 %**。样品 3 在 1936 MPa 断裂，所以影响最大，写报告讨论误差时要提。

### 每个样品的汇总（summarize_metal.py → processed_data/metal/summary/）

- 文件名为 `sample_<n>_<材料>.dat`（如 `sample_2_annealed_hot-worked_ASTM_A-36_steel.dat`）。材料名取自 `.dat` 头部，非字母数字的连续字符换成 `_`，保留连字符。
- 头部写明材料、A₀（DAQ 头部）、L₀（三次卡尺读数平均，按 0.01 mm 写出尾零，如 50.90）、修约规则和注意事项；样品 2、3 各有专属注记（屈服平台；R5/R6 的取用）。
- 数据区每行依次为：未修约值、报告值、`#` 后的量名、单位和来源。`np.loadtxt(..., comments="#")` 读出 5×2 数组，行序固定：
  1. 模量 E（`calc_modulus`：`-1` 纯弹性加载，拟合窗为峰值应力的 25–85 %，即 72–242 MPa；描述里附拟合行数和 R²）；
  2. σ_y；
  3. UTS；
  4. %EL；
  5. U_T。
- **只报 `-1` 的模量**（用户 2026-12-01 决定，汇总里已删去 `-2` 那一行）：46.4 / 44.7 / 43.5 GPa，都是横梁表观值。`-2` 的斜率（50.2 / 49.3 / 57.6 GPa）只留在 0.2 % 偏移法里用。
- **`-1` 的拟合窗为峰值应力的 25–85 %**（`calc_modulus.FIT_LOW/FIT_HIGH`，用户 2026-12-01 选定），三个样品都是 72–242 MPa、113–120 个点。原先与偏移法共用 20–50 %（57–143 MPa，42.0 / 40.5 / 38.6 GPa）。
  - 用户最初提议按**应变** 0.3–0.7 % 取窗、加大窗口以“提高拟合精确度”。实测**加大窗口不降低统计误差**：曲线斜率随载荷上升，窗越大弯曲越多，斜率的 OLS 标准误差反而从 0.11–0.18 增到 0.14–0.20 GPa，R² 下降。残差的 lag-1 自相关 0.98–0.99，所以 OLS SE 低估真实不确定度（`modulus.dat` 第 9、10 列）。
  - 按应变取窗时三个样品不在同一应力段：3-1 的 toe 长，0.3–0.7 % 从 43 MPa 起，另两个约从 70 MPa 起，模量相差 ±7 %。按应力 25–85 % 取窗相差 ±3.3 %，是三种取法里最一致的；样品 1、2 的这一段正好对应 0.3–0.7 % 应变。
  - **不要把应变窗用到 `-2` 的偏移拟合上**：3-2 的 0.3–0.7 % 落在 toe 里（O' 在 0.43 %），会大幅改变 σ_y。
- 下面是 `-1` 与 `-2` 模量差别的依据：
  - **两者测的是同一个东西**：按相同载荷段比较，`-1` 与 `-2` 的局部表观模量只差 1–3 GPa（个别 4 GPa），例如样品 1 在 4.5–6 kN 为 49.3 / 49.5 GPa；三种钢在同一载荷段也几乎相同。
  - 表观模量随载荷升高：1.5–3 kN 约 40 GPa，7.5–10 kN 约 51 GPa，3-2 到 15–40 kN 约 58 GPa。原因是楔形夹具越拉越紧、加载链变硬。
  - 所以差别全来自拟合窗所在的载荷段：`-1` 为 1.6–4.0 kN，`-2` 为 3.1–8.6 kN（样品 1、2）和 11.1–27.2 kN（样品 3）。样品 3 的 57.6 GPa 不代表淬火钢更硬。
  - 所以比较样品时用 `-1` 的值（同一载荷段）；`-2` 的斜率只用于 0.2 % 偏移线，E8 要求偏移线平行于同一条曲线的直线段。
- 报告值一律 3 位有效数字、不带不确定度（教授 2026-12-07 定，见「exp_4 报告：只报 3 位有效数字」）。原规则：模量对齐 2SE_m 的末位并附 2SE_m；应力 4 位；%EL 按 0.01 mm 分辨率定位数；U_T 3 位。
- 当前报告值：

| 样品 | E（`-1`） | σ_y | UTS | %EL | U_T |
|---|---|---|---|---|---|
| 1 | 46.4 GPa | 538 MPa | 622 MPa | 11.7 % | 68.2 MJ/m³ |
| 2 | 44.7 GPa | 404 MPa | 533 MPa | 24.8 % | 122 MJ/m³ |
| 3 | 43.5 GPa | 1730 MPa | 1940 MPa | 2.88 % | 81.9 MJ/m³ |

### exp_4/figures/metal/

`plot_metal.py` 每个 `.dat` 出一张 `stress_strain_sample_<n>-<k>.svg`（2026-12-07 起不写 PDF）。颜色：样品 1 红 `#d62728`、2 蓝 `#1f77b4`、3 绿 `#2ca02c`，三色已过色盲校验。

- **所有图都不画标题**（用户 2026-12-01 要求，`SHOW_TITLE = False`）。但布局时仍临时设上标题再 `tight_layout()`，之后清掉，做法同 exp_1。所以六张图的绘图区都是标准的 8.089 × 8.089 in（已核对）。`SPECIMENS` 里的 `title` 只在重新打开标题时才用。
- **图例文字是材料**：`AISI 1018 (cold-rolled)`、`ASTM A-36 (annealed)`、`AISI 1095 (quenched)`（用户要求，取代 `Sample n-k`）。同一样品的 `-1`、`-2` 图例相同，所以文件名改由曲线的 `name` 键给出（`sample_<n>-<k>`），不再取自图例文字。

比脚手架多出的功能：

- `ONE_FIGURE_PER_CURVE`（同 exp_1），文件名取 `name`，没有时取图例文字（保留连字符）。
- 曲线可带 `title`、`legend_loc`、`xlim`、`ylim`；单曲线图用它们替代全局的 `TITLE`、`LEGEND_LOC` 和自动坐标范围。
  - `RUN_LAYOUT` 按 `-1` / `-2` 统一设置。`FIGURE_LAYOUT` 按单张图覆盖，目前只有 3-2 的 `xlim`。
- 图例位置支持 `upper` / `lower` 加 `left` / `center` / `right`，按 `RUN_LEGEND_LOC` 分配：
  - `-1` 用 `upper left`，并把 y 轴上限固定为 **400 MPa**（`RUN_LAYOUT` 里的 `ylim`，原为自动的约 300 MPa）。
    - 拟合窗改成 25–85 % 后矩形顶到 242 MPa，在自动轴上会伸进左上角图例；放右下角时，图例左上角又会压住 3-1 低矮的 toe。
    - 加上 `Linear fit` 后图例有四项、高 155 pt：350 MPa 时与矩形重叠约 1–2 pt，所以改为 400 MPa。现在矩形顶在轴高的 62 %，图例底在 70 %，相距 48 pt。三张 `-1` 图因此 y 轴相同。
  - `-2` 用 `lower right`：去掉断裂后的行以后右下角空了；原先用 `lower center` 时，3-2 的四项图例会盖住拟合窗矩形的右下角。
  - 改字号、图例文字、拟合窗或叠加内容后，用测图例框到各元素最小间距的办法检查。当前最小间距：
    - `-1` 拟合窗 48 pt。
    - `-2` 图例有七项（加了 σ_s、UTS、ε_f）。3-2 若用自动横轴，图例离偏移线只剩 1.4 pt，所以横轴右端设为 7.5 %（`FIGURE_LAYOUT`；曲线终于 5.98 %）。
    - 现在 3-2 的偏移线 23.6 pt、曲线 35.1 pt、拟合窗 40.5 pt；1-2、2-2 ≥ 81.7 pt。
- **应变零点平移到 O'**（`SHIFT_TO_CORRECTED_ZERO`，教授 2026-12-01 要求）：
  - 每张图的应变都减去本次加载的 e₀，e₀ 由 `elastic_fit()` 按 `fit_window_fractions()` 拟合得到（`-1` 用 25–85 %，`-2` 用 20–50 %）。
  - 曲线、拟合窗、拟合线、偏移线都随之平移，各函数带 `shift` 参数。所以 `-2` 的偏移线正好从应变 0.2 处起；O' 前的数据落在负应变上（−0.14 至 −0.43 %）。
  - 负数刻度用 Unicode 减号。
- **O' 与线性外推段**（`SHOW_ORIGIN_MARK`、`SHOW_EXTRAPOLATION` + `ORIGIN_*`、`EXTRAPOLATION_*`，`draw_corrected_zero()`）：六张图都画，是**一个 artist**。
  - 弹性线从 O'（原点）画到拟合窗第一行的应变，用**曲线自身颜色**的 3 pt 虚线，以区别于黑色的拟合线和偏移线；`markevery=[0]` 在原点画空心黑圈，zorder 2.3。
  - 所以图例里只有一项 `Corrected zero point`，图标是虚线加圆圈，不额外占一行（加一行会让 `-1` 图例重新压到拟合窗、3-2 图例压到拟合窗）。
  - `-1` 图上外推段的终点正好是黑色拟合线的起点，两者连成一条线。
  - 2-2 的 O' 与曲线起点挤在一起（应变轴到 26 %），是比例所限。
  - **图例文字为 “Corrected zero point”**（用户 2026-11-30 要求用标准名）。各处的叫法：
    - ASTM E8/E8M-21 附录 X5.9 不给名字，只标 O'，描述为 “the intersection of the elastic loading line with the strain axis”。
    - ASTM D638-14 附录 A1（Toe Compensation，塑料）称之为 “corrected zero point”（A1.1）/ “corrected zero-strain point”（A1.2、A1.3）。2026-12-01 已对照 [exp_4/D638.38935.pdf](exp_4/D638.38935.pdf) 原文核实。
    - 厂商资料（Thwing-Albert “Toe Compensation”）把这个过程叫 toe compensation，说它 “corrects the X-Axis zero point”，弹性线外推的交点叫 “the new zero or start point for analysis”。
    - New Mexico Tech 的讲义只叫 “x-intercept”，修正后的应变列叫 “Toe Corr Strain”。
  - 换成这个较长的文字后，测过图例框与各元素的最小间距：3-1 的曲线 16 pt、3-2 的拟合窗 19.5 pt，其余 ≥ 23 pt，互不遮挡。
- **拟合窗**（`SHOW_FIT_WINDOW` + `FIT_WINDOW_*`，`draw_fit_window()`）：**六张图都画**（`-1` 是用户 2026-12-01 要求加的）。它是把拟合段框起来的矩形（用户要求 x、y 两个方向的范围都要体现）：
  - x 取参与拟合各行的最小到最大应变，y 取该次加载峰值应力的 20–50 %；
  - 浅灰填充（透明度只作用在填充上）加 2 pt 深灰边框，zorder 1，在曲线下方；
  - `-1` 的拟合窗取自 `calc_modulus`（25–85 %），给出汇总里的模量；`-2` 的取自 `calc_offset_yield`（20–50 %），给出 0.2 % 偏移线的斜率。由 `fit_window_fractions()` 按 run 分派。O' 标记也用同一个拟合：`-1` 的 O' 就是 `modulus.dat` 里的 O'（0.168 / 0.142 / 0.232 %）。
- **0.2 % 偏移线**（`SHOW_OFFSET_LINE` + `OFFSET_LINE_*`，`draw_offset_line()`）：只画在 `calc_offset_yield.RUNS` 的三张 `-2` 图上。黑色虚线，从零应力画到 1.1 σ_y，zorder 2.2，压在曲线上方。

- **模量拟合线和拟合参数**（`SHOW_FIT_LINE`、`SHOW_FIT_TEXT` + `FIT_LINE_*`、`FIT_*`，`draw_fit_line()`、`draw_fit_text()`）：只画在 `calc_modulus.RUNS` 的三张 `-1` 图上（用户 2026-12-01 要求，画法照 exp_1）。
  - 拟合线：黑色虚线 3 pt，跨拟合窗内各点的应变范围，zorder 2.2；图例 `Linear fit`。
  - 拟合参数：写在绘图区上方、取代标题，28 pt 粗体，两行左对齐：`E = 46.4 GPa` 和 `R² = 0.999`，数字取自 `calc_modulus` 的报告字符串（3 位有效数字，不带不确定度；2026-12-07 前是 `m = 46.4 ± 0.3 GPa  (m ± 2SE_m)` 和 `R² = 0.99871`）。
  - E 以 GPa 写出，即应变按小数计的斜率。符号原为 m，2026-12-07 按用户要求改为 E（`FIT_SYMBOL`）。
  - 没有照搬 exp_1 的第三行（α ± 含 L₀ 项的合成不确定度）：exp_4 还没有为 E 定不确定度预算，用户需要时再加。
  - 文字块不参与布局（`set_in_layout(False)`），保存时用 `bbox_extra_artists` 纳入，所以 `-1` 图比 `-2` 图高，但绘图区一样大。

- **断裂点**（`SHOW_FRACTURE` + `FRACTURE_*`，`draw_fracture()`）：只画在三张 `-2` 图上（`-1` 没拉断），用户 2026-12-07 要求。
  - 断裂点画一个黑色 ×（16 pt，线宽 3 pt），图例写断裂时的应变 “ε_f = 12.3 %”。三个样品依次为 12.3 / 25.4 / 5.98 %。
  - 数值是 `calc_elongation.curve_elongation()` 的 e_f − e₀：从 O' 量起，含断裂瞬间的弹性应变，所以不是 %EL。
  - 有效数字：3 位（`VALUE_SIGFIGS`，图上所有数值共用，教授 2026-12-07 的规定）。
    - 之前按 %EL 的分辨率规则（25.35 %）。
    - E8 和 D638 都没有规定伸长的修约位数，E8 X3.4.6.3 只要求不多于最不精确的输入。

- **屈服强度和 UTS**（`SHOW_STRENGTHS` + `STRENGTH_*`、`YIELD_MARKER`、`UTS_MARKER`，`draw_strengths()`）：只画在三张 `-2` 图上，用户 2026-12-07 要求“像聚合物一样”。
  - σ_s 用空心黑菱形，画在 0.2 % 偏移线与曲线的交点上，即 `calc_offset_yield.offset_yield()` 的 (ε_y, σ_y)，与偏移线用同一次计算。UTS 用空心黑方块，画在整条曲线的最大应力处。
  - 图例写 “σ_s = 538 MPa”“UTS = 622 MPa”，3 位有效数字（`VALUE_SIGFIGS`），≥ 1000 时照写全数（3-2 为 1730 / 1940 MPa）。σ_s 这个符号与聚合物图一致；summary 里写作 sigma_y。
  - 3-2 的 UTS 就在断裂点上（1935.8 对 1935.5 MPa），方块和 × 重叠成一个带叉的方框。
  - **以前的“图上不标屈服应力数值”（用户要求）已被这次要求取代。**

  图例依次为曲线、`Fit window`、`Linear fit`（仅 `-1`）、`0.2% offset`（仅 `-2`）、`Corrected zero point`（含外推段）、σ_s、UTS、ε_f（后三项仅 `-2`）。**不画断裂点的弹性卸载线**（用户 2026-12-01 要求）。拟合窗、拟合线和偏移线都由 `import calc_modulus` / `calc_offset_yield` 现算，与 modulus.dat、offset_yield.dat 必然一致。
  - 当前矩形：1-2 为 0.467–0.820 %，2-2 为 0.417–0.733 %，3-2 为 1.108–2.100 %；参与拟合的点全部落在框内（已核对）。
  - **边框不能去掉**：2-2 的矩形在图上只有约 7 pt 宽，填充几乎全被 6 pt 的曲线盖住，要靠边框才看得出来。
  - 2-2 的应变轴到 27 %，0.2 % 偏移在图上只有约 4 pt 宽，偏移线在弹性段几乎贴着曲线，只在屈服平台处看得出交点；1-2 约 8 pt、3-2 约 15 pt，都看得清。

## exp_4/polymer/ 的拉伸数据

六个聚合物试样，各拉一次到断裂（2026-12-01 开始处理）。文件格式与金属相同。

| run | 源文件 | DAQ 运行名 | 表格行（A 列标签） | 材料 | 横梁速度 名义 / 实测 (mm/min) | A₀ (mm²) | L₀ (mm) |
|---|---|---|---|---|---|---|---|
| LDPE-1 | `LDPE_1_50mmps.txt` | ldpe 1-not_quenched | 16（LDPE 1 Rec） | LDPE, not quenched | 50 / 49.93 | 22.16 | 13.79 |
| LDPE-2 | `LDPE_Quenched.txt` | ldpe-quenched | 18（LDPE 2 Quench） | LDPE, quenched | 文件名未写 / 49.92 | 18.73 | 17.22 |
| HDPE-1 | `HDPE_1_50mmps.txt` | hdpe-1 | 20（HDPE 1 Rec (50)） | HDPE, not quenched | 50 / 49.93 | 22.27 | 14.22 |
| HDPE-2 | `HDPE_2_5mmps.txt` | hdpe-2-5mm/min | 22（HDPE 2 Rec） | HDPE, not quenched | 5 / 4.99 | 22.49 | 12.33 |
| HDPE-3 | `HDPE_3_500mmps.txt` | hdpe-not-quenched-3 | 24（HDPE 3 Rec） | HDPE, not quenched | 500 / 498.8 | 19.44 | 15.12 |
| HDPE-4 | `HDPE_Quenched_50mmps.txt` | hdpe-quenched | 26（HDPE 4 Quench） | HDPE, quenched | 50 / 49.92 | 18.99 | 15.06 |

- **文件与表格行的对应**由 DAQ 头部的 A₀、L₀ 确定：它们与表中 K 列、L–N 三次平均逐一吻合（差 ≤ 0.005，头部只写到 0.01）。`calc_elongation_polymer.sheet_row()` 每次运行都核对，不符就报错。
- 文件名里的 “mmps” 实际是 mm/min，实测速度证实了这一点。
- 表中 “Rec” 的含义未确认。DAQ 运行名写的是 not quenched，所以材料写作 not quenched。
- **表格聚合物部分的布局**：B–D 厚、G–I 宽、K 截面积、L–N 标距（O 为平均）、P–R 断后标距（S 为平均）、T 标距变化、V/W DSC 质量。
  - 表自带的 T16、T22 用的是 P − O（只取第一次断后读数），其余四行用的是 S − O。
  - 脚本统一取三次原始读数的平均，不读 T 列。

### 数据上的事实（`process_polymer.py` 已处理）

- 载荷比例系数都是 0.125 kN/V。位移比例系数为 20 mm/V，HDPE-2 为 30 mm/V、HDPE-3 为 5 mm/V。
- **位移通道是 12 位输出**：读数按 20 V / 4096 = 4.883 mV 一级跳变。
  - 除 HDPE-3 外的 11 个拉伸文件（金属和聚合物）都是这样，相邻读数之差对 4.883 mV 格点的相干度为 0.67–0.90。
  - HDPE-3 每行要走约 68 格，这个检验看不出来，所以它的步长未定。
  - 聚合物（20 mm/V）每级 0.098 mm，即 0.57–0.71 % 应变；HDPE-2（30 mm/V）每级 0.146 mm，即 1.19 %。
  - 只写在这里，`.dat` 头部不写。
  - 5 mm/min 时位移约每 1.8 s 才跳一级，所以 HDPE-2 的起始段呈台阶状。
  - 金属每级 ≤ 0.01 mm（≤ 0.02 % 应变），可以忽略。
- **位移读数上限约 10 V**：HDPE-4 从 Itteration 1222 起位移停在约 201.17 mm（10.06 V），载荷仍在变化，直到断开（最后受载行 Itteration 1226，载荷在 1228 归零）。
  - 所以这几行的记录应变（约 1326.6 %）是下限。`process_polymer.corrected_strain()` 按实测速度外推：最后受载行为 1331.47 %，断裂点为 1333.68 %。
  - 其余五个文件的位移读数最高不到 7.6 V。
- **采样稀疏**：横梁速度恒定。50 mm/min 时每行约 1.2 % 应变，弹性段只有几行。500 mm/min（HDPE-3）时每行 11 % 应变，从开始拉到最后受载只有 6 行，下一行载荷就归零。
- **起始段有夹具打滑的迹象**：HDPE-2 在约 7 MPa、HDPE-4 在约 10 MPa、LDPE-1 在约 8 MPa 处，载荷先突降再上升。
- **第一个应力极大值**（屈服）：

  | run | 应力 (MPa) | 应变 (%) |
  |---|---|---|
  | LDPE-1 | 12.38 | 40 |
  | LDPE-2 | 9.73 | 104 |
  | HDPE-1 | 32.68 | 20.5 |
  | HDPE-2 | 27.62 | 21.3 |
  | HDPE-3 | 34.79 | 30.3 |
  | HDPE-4 | 26.49 | 18.7 |

  - LDPE-2、HDPE-4 之后明显应变硬化，LDPE-2 的最大应力 14.85 MPa 出现在断裂前。
  - 聚合物的屈服强度：用户 2026-12-01 先定 0.2 % 偏移法，读过 D638 后改为 D638 的屈服点（即第一个极大值）；2026-12-02 拟合窗修正后又改回 0.2 % 偏移法；**2026-12-07 教授定为按 D638，改回屈服点**。见「屈服强度与拉伸强度：ASTM D638」。

### 载荷零点：断裂后读数（2026-12-01，`LOAD_ZERO = "after_fracture"`）

- **两个零点不一致**：六个文件第一行的载荷都是负的（−0.006 至 −0.048 kN）；断裂后读数稳定在 +0.006 至 +0.017 kN（取中位数，sd ≤ 0.0025 kN）。两者相差 0.017–0.055 kN，即 0.9–2.5 MPa，相当于第一个极大值的 4–15 %。
- **零点取断裂后读数**：
  - 断裂后的读数集中在 0.006–0.017 kN（极差 0.011 kN），第一行却从 −0.006 散布到 −0.048 kN（极差 0.042 kN，约 4 倍）。
  - 若按第一行归零，LDPE-1 断开后还“带着” 1.87 MPa，是其最大应力的 13 %，这不可能。
  - 按断裂后读数为零，试样开拉前处于 0.9–2.5 MPa 的压缩状态（夹持时产生），所以曲线从负应力起步。
- 金属也有同样大小的差（2-2 为 +0.034 kN，3-2 为 −0.018 kN），但不到金属峰值载荷的 0.3 %，所以金属仍按第一行归零。
- **怎么切换**：`LOAD_ZERO = "first_row"` 回到金属的做法。最后受载行和断裂点总是用断裂后零点找，所以两种设置截出的行相同。
- `.dat` 头部同时记录 Fz（所用零点）、F0（第一行）和 (F0 − Fz)/A₀。
- **零点不影响 %EL**：曲线路线的 %EL 是加载线与卸载线在零应力轴上两个交点的距离，两线平行，改变零点只会把两个交点一起平移。

### 断裂点：载荷归零处（与金属不同）

**用户 2026-12-07 定**：D638 没有规定怎么在记录里定断点，只说取 “the moment of rupture”（§10.6、§11.3.1.2、A2.8.1，已对照原文核实）。所以聚合物的断裂点取**断开后载荷第一次回到零的那一行**：`.dat` 到这一行为止，ε_f 取这一行的应变。金属仍按 E8（§7.11.3.3 / 7.11.3.4）。

`process_polymer.py` 区分两个点（载荷都以断裂后读数为零）：
- **最后受载行**（`last_loaded_row()`；在 `.dat` 上用 `last_loaded_index()`）：载荷骤降前的最后一行。规则就是 2026-12-07 之前的断裂点规则：
  - 从记录末尾往前找，末尾连续低于 10 % 最大载荷的行是断开状态，取这段之前的一行；
  - 再往前越过单行降幅超过起点载荷 30 % 的行（`FRACTURE_DROP_REL`）。只有 HDPE-4 用到：Itteration 1226 → 1227 降 43 %（部分断开），下一行才完全断开。HDPE-3 断前最后一步降 19 %，不越过；阈值取 19–43 % 之间任何值，结果都相同。
  - 断裂应力（`yield_point.dat`）和 %EL 曲线路线的弹性卸载都从这一行算。
  - `last_loaded_index()` 以 `.dat` 末行（断裂点）的应力为零，所以不受 `LOAD_ZERO` 影响。
- **断裂点**（`fracture_row()` / `fracture_index()`）：最后受载行之后第一行载荷 ≤ 1 % 最大载荷（`ZERO_RETURN_FRAC`）的行。`.dat` 截到这里，ε_f（图上的 ×）和韧性的积分上限都取它。
  - 断开后读数的标准差只有最大载荷的 0.04–0.33 %。阈值在 0.5–1.06 % 之间结果完全相同；1.07–4.65 % 只有 HDPE-2 提前一行（两行应变只差 0.01 %）。按 3 倍标准差判也是同样的行。

| run | 最后受载行（Itteration：记录应变，应力） | 断裂点（Itteration：记录应变，应力） | ε_f（从 O'） | 比最后受载行多 |
|---|---|---|---|---|
| LDPE-1 | 561：667.84 %，9.82 MPa | 562：668.54 %，−0.03 MPa | 666.4 % | 0.69 % |
| LDPE-2 | 935：852.50 %，14.37 MPa | 936：853.64 %，−0.37 MPa（回弹过零） | 853.0 % | 1.15 % |
| HDPE-1 | 269：280.49 %，3.63 MPa | 272：283.89 %，−0.01 MPa（撕裂，中间两行 2.61、1.52 MPa） | 283.1 % | 3.41 % |
| HDPE-2 | 8093：1090.74 %，5.14 MPa | 8095：1090.80 %，0.00 MPa（中间一行 0.30 MPa） | 1090.7 % | 0.06 % |
| HDPE-3 | 23：63.24 %，15.31 MPa | 24：74.31 %，−0.03 MPa | 71.1 % | 11.07 % |
| HDPE-4 | 1226：外推 1331.47 %，22.01 MPa | 1228：外推 1333.68 %，−0.03 MPa（中间一行 12.5 MPa） | 1334.1 % | 2.21 % |

- **ε_f 是断开区间的上端**：真正断开发生在最后受载行和断裂点之间，ε_f 比最后受载行多一到三个采样间隔。50 mm/min 时多 0.7–3.4 %，5 mm/min 的 HDPE-2 只多 0.06 %，相对 280–1330 % 的 ε_f 可以忽略；HDPE-3（500 mm/min）多 11 %，所以它的 ε_f 最粗。
- **金属的规则在 HDPE-3 上误判**：金属是从最大载荷往后找第一个单行降幅超过最大载荷 5 % 的点。HDPE-3 屈服后，载荷单行就下降 32 %，会把屈服峰当成断裂点。
- HDPE-1 从约 236 % 起载荷逐渐下降（撕裂），没有骤降，按 10 % 规则最后受载行在 280.49 %，再过三行载荷才归零。
- 截掉的行数：LDPE-1 80、LDPE-2 19、HDPE-1 33、HDPE-2 61、HDPE-3 72、HDPE-4 410。
- **改动前**（断裂点 = 最后受载行，`.dat` 截在那里）：ε_f 为 666 / 852 / 280 / 1090 / 60.0 / 1330 %，U_T 为 71.36 / 91.34 / 47.39 / 180.64 / 13.04 / 228.35 MJ/m³。断裂应力和 %EL 曲线路线不变。

### exp_4/processed_data/polymer/<run>.dat

- 列与金属相同：0 Time、1 Load、2 Displacement、3 Strain、4 Stress。其中 Stress = (F − Fz)/A₀，Strain = (D − D₀)/L₀，D₀ 取第一行。第 1、2 列与源文件逐值相同（已核对）。
- 头部记录材料、源文件、比例系数、A₀ 和 L₀、名义与实测横梁速度、零点（Fz 和 F0）、断裂点和最后受载行（Itteration）、位移饱和情况。
- `.dat` 结束于断裂点（载荷归零处），所以末端有一段载荷落回零的行（1–3 行）。
- `process_polymer.read_dat(run)` 读回各列和头部的数值。
- `process_polymer.corrected_strain(curve)` 返回把饱和行按实测横梁速度外推后的应变（只有 HDPE-4 的最后 7 行会变）。%EL 曲线路线、韧性和图上的 ε_f 都用它。`.dat` 本身保留原始记录。

### 延伸率 %EL（calc_elongation_polymer.py → elongation.dat）

用户要求用弹性卸载线法核对实测 %EL，理由是聚合物塑性变形很大，断后标距不一定量得准。

- **实测路线**：L₀ 取 L–N 三次平均，L_f 取 P–R 三次平均，%EL_meas = (L_f − L₀)/L₀ × 100。
- **曲线路线**：%EL_curve = e_b − e₀ − σ_b/m，与金属的弹性卸载线做法相同。e_b、σ_b 取最后受载行（`process_polymer.last_loaded_index()`），不取断裂点：断裂点在载荷归零处，没有可卸的弹性应变。2026-12-07 改断裂点时这条路线的数值不变。
  - m 和 e₀ 与 0.2 % 偏移法共用 `calc_offset_yield_polymer.elastic_fit()`（见下一节），所以每个 run 只有一个 O'（金属也是这样：`calc_elongation` 用 `calc_offset_yield` 的第 2 步）。
  - **拟合窗对结论没有影响**：
    - σ_b/m 只占 %EL_curve 的 0.2–2.4 %（HDPE-3 为 18 %）。
    - 拟合窗在 20–50 %、20–80 %、10–50 % 之间换，%EL_curve 最多变 9 个百分点（约 1 %）。

当前结果（拟合窗 LDPE 10–50 %、HDPE 20–80 %）：

| run | %EL_meas | 断后三次读数 (mm) | %EL_curve | ΔL_meas − ΔL_curve | 比值 meas/curve | L_drawn (mm) |
|---|---|---|---|---|---|---|
| LDPE-1 | 488.5 % | 81.43 / 78.95 / 83.01 | 656.0 % | −23.11 mm | 0.74 | 18.5 |
| LDPE-2 | 445.0 % | 97.87 / 89.92 / 93.72 | 832.2 % | −66.68 mm | 0.53 | 32.2 |
| HDPE-1 | 280.0 % | 53.29 / 54.86 / 53.96 | 278.4 % | +0.23 mm | 1.006 | 14.1 |
| HDPE-2 | 1022.0 % | 137.58 / 139.44 / 137.88 | 1088.4 % | −8.22 mm | 0.94 | 13.1 |
| HDPE-3 | 35.8 % | 20.81 / 19.92 / 20.86 | 50.8 % | −2.28 mm | 0.70 | 21.5 |
| HDPE-4 | 692.3 % | 127.34 / 112.39 / 118.24 | 1321.4 % | −94.74 mm | 0.52 | 28.7 |

**两条路线量的不是同一段长度。**
- 曲线应变 = 横梁位移 / L₀。横梁位移含标距线以外的全部伸长（平行段其余部分、过渡段、夹持区），所以 %EL_curve 是标距段伸长的**上限**；实测值只要不超过它就不矛盾。
- 六个试样全部满足这个条件。HDPE-1 超出 0.23 mm，小于其三次读数的散布 1.57 mm。

逐个试样的结论：
- **HDPE-1、HDPE-2：两条路线一致**，差 0.2 mm 和 8 mm（0.6 % 和 6 %）。冷拉区基本没有越出标距线，实测值得到确认。
- **LDPE-1、LDPE-2、HDPE-4：曲线值是实测值的 1.3–1.9 倍。**
  - 差 23–95 mm，远大于三次读数的散布（4–15 mm）；连三次中最大的读数也远低于曲线值。所以不是读数误差。
  - **L_drawn 的估算**：L_drawn = L₀ · %EL_curve/%EL_meas。若差距全来自标距外的伸长，且标距外的材料也拉到与标距内相同的拉伸比 λ_g = L_f/L₀，横梁的塑性行程相当于拉开了 L_drawn 长的原始试样，即 L₀ 的 1.3–1.9 倍，也就是颈缩扩展到了标距线以外。
  - 试样平行段的长度没有记录。若用户知道，可以核对 L_drawn 是否不超过它。
  - **另一个原因是断后的黏弹性回缩**（用户 2026-12-07 提出）：拉断卸载后，取向的非晶网络带着标距段慢慢回缩，断后量的标距因此偏短。
    - 曲线路线扣掉的 σ_b/m 只是沿初始斜率的瞬时弹性回复，不含随时间进行的回缩。
    - 若把差距全归于回缩，标距段要在断后缩短 22 % / 42 % / 44 %（LDPE-1 / LDPE-2 / HDPE-4）。
  - **两种原因现有数据分不开**，而且预测同一个规律：
    - 差距大的正是结晶度低的三个（LDPE 和两个淬火样品），未淬火的 HDPE-1、HDPE-2 只差 ≤ 6 %。
    - 两组淬火对照里淬火的差距都更大：LDPE 0.53 对 0.74，HDPE 0.52 对 1.01。
    - 结晶度低，可回复应变大（支持回缩）；也更容易把颈缩拉进肩部（支持标距外伸长）。
  - **之前的结论推得太快**：之前写的是“HDPE-1、HDPE-2 只差 ≤ 6 %，所以 HDPE-4、LDPE-2 的差距主要来自标距外的伸长”。但淬火降低结晶度，回缩量不能拿未淬火 HDPE 来类推，LDPE 更不能。
  - **怎么区分**（需要断开的试样还在）：
    - 看颈缩（变窄、发白）区有没有越过标距线进到肩部。越过了，说明有标距外伸长；没越过，差距只能来自回缩。
    - 现在重量一次标距线，和表里的断后读数比。比表里短，说明回缩还在继续。
    - DSC 给出的结晶度：HDPE 59.2 % 对淬火 55.1 %，LDPE 40.0 % 对淬火 26.8 %（淬火 LDPE 的值偏低，同温区比较是 30.7 % 对 26.8 %，见「exp_4/dsc/ 的 DSC 数据」）。淬火的结晶度都更低，与回缩的解释一致，但分不开两种原因。
    - 表里三次断后读数不单调（如 HDPE-4 为 127.34 / 112.39 / 118.24 mm），也没有记录测量时间，所以判断不了。
- **HDPE-3（500 mm/min）：无法精确核对。**
  - 只有 6 个数据点，断裂发生在 63.2 %（第 22 行）到 74.3 %（第 23 行）之间，m 由两点决定。
  - 所以曲线值 50.8 % 只能当粗略的上限；实测值 35.8 % 低于它。

**用户 2026-12-01 的决定**：
- 聚合物报告的 ductility 用实测 %EL（与金属一致），曲线路线只作上限核对。
- 这与 D638 不同：颈缩材料按 D638 §11.3 应报 nominal strain at break。用户知情后仍选 %EL。
- HDPE-4、LDPE-2 的断后读数散布大（15 mm、8 mm，即 L₀ 的 99 %、46 %），讨论不确定度时要提。
- %EL_curve 不能替代实测值：分母是 L₀，分子却含 L₀ 以外的伸长。
  - D638-14 §11.3.2 的 nominal strain 用夹具间距作分母（已核实，见「ASTM D638-14 要点」）。
  - 本实验没有记录夹具间距。

### 屈服强度与拉伸强度：ASTM D638（calc_yield_point_polymer.py → yield_point.dat）

**教授 2026-12-07 确认：聚合物的屈服强度按 D638 取屈服点应力。** 报告的屈服强度和拉伸强度都取自本节；0.2 % 偏移法只作对照（见下一节）。
- 来历：用户起初选 0.2 % 偏移法，2026-12-01 读过 D638 后改为屈服点；2026-12-02 拟合窗修正后改回偏移法；2026-12-07 问过教授后改回屈服点。**不要再提议改用偏移法作报告值。**
- D638 和 Callister 都把塑性聚合物的屈服强度定义为屈服点（极大值）的应力：D638 A2.23 是“除非另有规定”；Callister 7th ed. §15.2（p. 525）写的是“the yield point is taken as a maximum on the curve … The stress at this maximum is the yield strength (σy)”。
- 偏移法是 D638 允许的另一种规定（A2.6），但要注明偏移量。
- 文献值按屈服点给出：Callister Table 15.1 的屈服强度为 LDPE 9.0–14.5、HDPE 26.2–33.1 MPa；Dow 数据表的是 tensile strength at yield。所以报告值可以直接与文献比较。
- Callister 同一段把塑性聚合物的 TS 定义为断裂时的应力（Fig. 15.2）；summary 的 UTS 按 D638 取整条记录的最大应力，断裂应力在 `yield_point.dat`。

- **屈服点**（A2.22）= `calc_offset_yield_polymer.first_maximum()`，即 200 % 应变以内的最高应力。
  - 只有它之后应力下降超过 `YIELD_DROP_MIN` = 5 % 时，才算零斜率点（Note A2.9）。“之后”只看到 200 % 应变或最后受载行为止，不含断开时落回零的那段。
  - 六个试样之后的最低应力依次是屈服应力的 0.80 / 0.87 / 0.49 / 0.53 / 0.44 / 0.52。
- **屈服强度**（A2.23）= 屈服点应力（D638 的默认定义，报告用）。
- **拉伸强度**（A2.18）= 整条记录的最大应力。最大值就是屈服点时记 at yield，在屈服点之后时记 at break。
- **断裂应力**：最后受载行（`process_polymer.last_loaded_index()`）的应力，即载荷骤降前的最后一个读数。断裂点在载荷归零处，那里的应力约为 0，见「断裂点：载荷归零处」。
- **有效数字**：按 D638 §11.2 取 3 位（`STRESS_SIGFIGS`）。
- **应变**：从 O' 量起，用的是横梁位移 / L₀，不是 D638 §11.3.1 的 percent elongation。

当前结果（MPa；载荷零点取断裂后读数；应变从 O' 量起，只有应变随拟合窗变化）：

| run | 屈服强度（屈服点应力） | 屈服点应变 | 拉伸强度 | 断裂应力 |
|---|---|---|---|---|
| LDPE-1 | 12.4 | 38.1 % | 12.4（at yield） | 9.82 |
| LDPE-2 | 9.73 | 103.1 % | 14.8（at break，847 %） | 14.4 |
| HDPE-1 | 32.7 | 19.7 % | 32.7（at yield） | 3.63 |
| HDPE-2 | 27.6 | 21.2 % | 27.6（at yield） | 5.14 |
| HDPE-3 | 34.8 | 27.0 % | 34.8（at yield） | 15.3 |
| HDPE-4 | 26.5 | 19.2 % | 26.5（at yield） | 22.0 |

- **LDPE-2 的屈服点是一段宽而有锯齿的缓坡顶部。**
  - 按 20 % 应变一段线性拟合，斜率在 90–110 % 才第一次转负。25 % 处的 8.70 MPa 小鼓包所在的那一段斜率仍为正，所以不算屈服点。
  - 顶部锯齿约 ±0.15 MPa（载荷本身的起伏，远大于开拉前读数的噪声约 0.014 MPa）。原始最大值 9.73 MPa 比 90–110 % 段的平均 9.37 MPa 高约 4 %。
- **数据波动对 σ_s 的影响**（用户 2026-12-07 问）：
  - **D638 没有平滑或滤波的规定**：屈服点取第一个零斜率点（A2.22），数据散布靠至少 5 根试样的平均值和标准差处理（§7.1、§11.6–11.7）。Table 5 里 LDPE 屈服应力即使每个结果是 5 根的平均，实验室内标准差也有 2.8–3.4 %。
  - **ASTM 里明文处理噪声的只有 E8 Note 40**（金属的均匀伸长）：
    - 最大力附近的平台定义为与峰值相差 0.5 % 以内的连续点，阈值约为噪声幅度的 5 倍，0.1–1.0 % 都可以，取平台中点的应变。
    - 强度本身仍取记录的最大力。
    - E8 对不连续屈服：多个峰时取第一个为上屈服强度；下屈服强度取最小值，但忽略瞬态（§7.7.3）。
    - E8 X3.3.4 让计算机采集系统按 Guide E1856 校验。
  - **本批数据**：先按 ±2.5 % 应变窗口对应力取平均再求最大值。
    - LDPE-2 的 σ_s 从 9.73 降到 9.50 MPa（−2.4 %）；±1 % 窗为 9.63，±5 % 窗为 9.45。屈服点附近波动的标准差为 0.145 MPa。
    - 其余五个变化 ≤ 0.4 %，3 位有效数字下最多差末位；这点下降主要是平滑把真实的尖峰削平了。
  - **现行仍取原始最大值**（D638 的字面做法），报告讨论误差时说明 LDPE-2 的波动和平滑后的值。
- **速率与淬火的影响都看得出来**：
  - HDPE 5 → 50 → 500 mm/min 的屈服点应力为 27.6 → 32.7 → 34.8 MPa，单调上升。
  - 淬火后屈服点应力降低：HDPE 26.5 对 32.7，LDPE 9.73 对 12.4。
- **与 D638 循环试验同一量级**（Table 5）：LDPE 10.6–13.1 MPa，HDPE 24.3–28.3 MPa。
- **载荷零点影响强度值**：若改按第一行归零（`LOAD_ZERO = "first_row"`），所有强度都会高 0.9–2.5 MPa。

### 0.2 % 偏移法屈服强度（聚合物，calc_offset_yield_polymer.py → offset_yield.dat，只作对照）

**只作对照**：报告的聚合物屈服强度按 D638 取屈服点（教授 2026-12-07 确认，见上一节）。summary 头部附上这里的偏移值。
- 来历：2026-12-01 用户先定 0.2 % 偏移法（我提议过用第一个应力极大值），读过 D638 后改用屈服点。
- 2026-12-02 拟合窗修正之后（LDPE 10–50 %、HDPE 20–80 %、至少 5 个点、交点取最后一次穿过），用户曾改回偏移法作报告值；2026-12-07 问过教授后又改回 D638。
- 起始段图上的偏移线 2026-12-02 加上，2026-12-07 按用户要求关掉（代码保留）。`elastic_fit()` 给出的 O' 和弹性斜率同时被其他脚本使用。

- **方法**：同金属，第 2b–4 步直接导入 `calc_offset_yield`。不同之处：
  - 拟合窗取第一个应力极大值的一段，按聚合物分：**LDPE 10–50 %，HDPE 20–80 %**（`FIT_WINDOWS`；`fit_window_fractions(run)` 用材料名逗号前的部分查表）。第一个极大值是 200 % 应变以内的最高应力，因为 LDPE-2 的全局最大值在断裂前。
  - **拟合至少 5 个点**（`FIT_MIN_ROWS` = 5，用户 2026-12-02 定）。窗内不够 5 行时：
    - 先往下补，只补应力 ≥ `FIT_FLOOR` = 0 MPa 的行，即试样已受拉；载荷零点取断裂后读数，开拉前和 toe 段都是负应力。
    - 还不够，再往上补，补到第一个极大值之前为止。
    - 往下补优先，因为窗口上限是按曲线开始变弯的位置定的。
    - 补完不到 2 行时窗口作废；2–4 行时照用，`calc_offset_yield_polymer.py` 会打印提示。
    - 补过的窗口，`lower` / `upper`（拟合窗矩形的上下边）取到最外侧拟合行的应力。
  - 现在只有 LDPE-1 补了行：10–50 % 只有 4 行，补上窗口下面的第 9 行（第一个极大值的 3 %，0.40 MPa；再下一行是 −1.22 MPa）。
  - HDPE-3 补不到：它在 0 MPa 与第一个极大值之间只有 24 %、77 % 两行，所以仍用 2 行。
  - 交点取**第一个极大值之前、曲线最后一次从上往下穿过偏移线的位置**（2026-12-02 起）：从窗口起点到第一个极大值之间，最后一个高于偏移线的行和它的下一行之间线性插值。到第一个极大值还在线上方时，σ_y 记为 nan。
    - 金属取窗口之后的第一次穿过。数据干净时第一次就是最后一次，两种取法相同。
    - 改成最后一次，是因为聚合物数据有台阶和打滑：
      - LDPE-1 第 13 行因位移台阶落到偏移线下方 0.04 MPa，第 14 行又回到线上，第 15 行才真正离开。按第一次取 5.21 MPa，按最后一次取 6.22 MPa。
      - HDPE-2 的台阶状曲线穿过偏移线 6 次，依次为 7.02 / 10.13 / 14.88 / 20.17 / 21.92 / 23.35 MPa，取最后一次 23.35 MPa。
      - HDPE-4 的打滑点（8.64 MPa）也会先穿过一次。
    - 弯曲曲线配宽窗口时（HDPE-1），窗内最后几行已在线下方，交点在窗内，这条规则同样适用。最早从窗口末端找、不加处理时，HDPE-1 往回外推得出错误的 7.09 MPa。
- **拟合窗的来历**：
  - 原为与金属偏移法相同的 20–50 %，窗内只有 3 / 5 / 2 / 34 / 2 / 4 行（LDPE-1、LDPE-2、HDPE-1、HDPE-2、HDPE-3、HDPE-4）。
  - 用户 2026-12-01 要求加宽，统一改成 20–80 %（12 / 14 / 6 / 63 / 2 / 7 行）。
  - 用户 2026-12-02 指出两个 LDPE 拟到了屈服前斜率变平的部分、O' 偏左，要求下调。所以 LDPE 改为 10–50 %（4 / 6 行），HDPE 保持 20–80 %。
  - 用户随后要求 LDPE-1 再包含窗口下面的一个点，并定下拟合至少 5 个点。于是 `FIT_MIN_ROWS` 改为 5，LDPE-1 变为 5 行。
- **LDPE 取 10–50 % 的依据**：
  - 两条 LDPE 曲线只在第一个极大值的 50 % 以下是直的。
    - 对 10–50 % 拟合线（补行之前）的残差：LDPE-1 到第 14 行（50.0 %）都 ≤ 0.34 MPa，在位移量化的量级；LDPE-2 到第 59 行（49 %）都 ≤ 0.08 MPa。
    - 再往上，LDPE-1 从 −0.9 MPa、LDPE-2 从 −0.4 MPa 起越来越负。
  - 20–80 % 窗时弹性线是割线：斜率 0.420 / 0.443 MPa/%，O' 在 −4.72 / −2.73 %。
  - 现为 1.011 / 0.730 MPa/%，O' 在 2.18 / 0.64 %，R² 0.978 / 0.998，窗内 5 / 6 行（第 9–13 / 54–59 行，0.40–5.31 / 1.16–4.80 MPa）。
  - 下限写 10 % 而不写 0：以 0 为下限时，窗的起点取决于载荷零点，按第一行归零（`LOAD_ZERO = "first_row"`）时开拉前的静止行也会进窗。现在 LDPE-1 靠 5 行规则补到 0.40 MPa 的那一行，结果与 0–50 % 窗相同。
- **HDPE 取 20–80 % 的依据**：
  - 下限不能超过 24 %，否则 HDPE-3 凑不出窗。所以不能照搬金属 `-1` 的 25–85 %。
  - 加宽后 HDPE-2、HDPE-4 的打滑和位移台阶被平均掉，R² 从 0.71、0.35 升到 0.94、0.86。HDPE-1 从 2 个点增加到 6 个。
  - 位移量化（每行 ±0.35 % 应变）对 2–3 个点的拟合影响很大，点多了就被平均掉。
  - 上限 80 % 是统一窗口时为避开 LDPE-2 的平台定的（它在 84 % 左右进入平台），HDPE 沿用。
  - **代价**：HDPE-1 窗口最后两点（第一个极大值的 70–77 %）已经在弯。
    - 斜率 2.83 MPa/%，20–70 % 窗为 3.91。
    - O' 在 0.84 %，比 20–70 % 窗偏左 1.3 个百分点。
    - 用户还没有要求改。
- **报告值不受拟合窗影响**：D638 屈服强度、拉伸强度、%EL、U_T 都不用弹性拟合。随拟合窗变的只有 O'、从 O' 量起的应变、%EL 曲线路线（最多变 9 个百分点）、偏移法的对照值，以及「模量为什么偏低」一节的表观模量。
- `elastic_fit(run)` 是四处共用的第 2 步：O'、拟合窗和偏移线都来自它，供本脚本、`calc_yield_point_polymer.py`、`calc_elongation_polymer.py` 和 `plot_polymer.py` 使用。
- `offset_yield.dat` 共 18 列，含第一个极大值、窗口敏感性和能算出结果的窗口数。报告值都按 D638 取 3 位有效数字（原为 4 位）。
- **敏感性窗口**：把该 run 的窗口上下限一起移动 −0.1、0、+0.1（`SENSITIVITY_SHIFTS`），同样按 5 行规则补行。LDPE 为 0–40 / 10–50 / 20–60 %，HDPE 为 10–70 / 20–80 / 30–90 %。

当前结果（MPa；报告值 3 位有效数字；ε_y 从 O' 量起；D638 屈服点应力见上一节）：

| run | σ_y（报告值） | ε_y | 窗口 −0.1 / +0.1 | 弹性拟合 | σ_y / D638 屈服点应力 |
|---|---|---|---|---|---|
| LDPE-1 | 6.22（6.22） | 6.36 % | 6.22 / 6.71 | 10–50 %，5 行（往下补 1 行），R² 0.978 | 0.50 |
| LDPE-2 | 4.91（4.91） | 6.93 % | 4.77 / 5.79 | 10–50 %，6 行，R² 0.998 | 0.50 |
| HDPE-1 | 23.86（23.9） | 8.63 % | 21.16 / 27.71 | 20–80 %，6 行，R² 0.945 | 0.73 |
| HDPE-2 | 23.35（23.4） | 10.56 % | 24.53 / 24.51 | 20–80 %，63 行，R² 0.942 | 0.85 |
| HDPE-3 | 27.18（27.2） | 16.45 % | 27.18 / 27.18 | 20–80 %，2 行（补不到 5 行） | 0.78 |
| HDPE-4 | 22.93（22.9） | 11.18 % | 23.31 / 23.00 | 20–80 %，7 行，R² 0.864 | 0.87 |

- LDPE-1 的 0–40 % 窗只有 4 行，往下没有 ≥ 0 MPa 的行，往上补 1 行后与主窗口相同，所以 σ_y 也相同。
- HDPE-3 的三个窗口都落在同样的 2 行上。它从 0 MPa 到断裂只有 6 行，交点几乎就是第 18 行的应力（26.93 MPa）再往上插值一点；真正的交点在 19–30 % 应变之间，那里没有数据。

用户改用 D638 屈服点时的 20–50 % 窗结果：σ_y 为 6.40 / 4.91 / 20.51 / 27.05 / 27.18 / 无（HDPE-4），10–40 % / 30–60 % 窗为 4.53 / 8.28、4.78 / 5.90、27.07 / 17.82、无 / 17.69、27.18 / 无、10.24 / 26.16。

**20–50 % 窗时这批数据撑不起 0.2 % 偏移法（用户 2026-12-01 据此改用 D638 屈服点）。** 下面前五条是当时的情况：
- **没有线性段**：曲线从起点就是弯的。50 mm/min 时，20–50 % 之间只有 2–5 行数据。
- **偏移量小于数据分辨率**：0.2 % 应变比位移读数的一级（0.6–1.2 %）还小，也比相邻两行的间隔小（50 mm/min 时 1.2 %，500 mm/min 时 11 %）。
- **打滑点落在拟合窗里**：
  - HDPE-2、HDPE-4 起始段的打滑都落在窗内。
  - HDPE-4 的弹性线 R² 只有 0.35，斜率偏小，偏移线在第一个极大值之前碰不到曲线。
  - HDPE-4 换成 10–40 % 窗时，交点正好落在打滑点上（10.24 MPa）。
- **对拟合窗非常敏感**：结果随窗口变化 30 % 以上。
- **σ_y 看不出速率趋势，第一个极大值看得出**：
  - HDPE 在 5 → 50 → 500 mm/min 下，σ_y 为 27.05 / 20.51 / 27.18，没有规律。
  - 第一个极大值为 27.62 / 32.68 / 34.79，单调上升。
  - 淬火的影响也只在第一个极大值上看得清：HDPE 26.49 对 32.68，LDPE 9.73 对 12.38。
- **现行窗口（LDPE 10–50 %、HDPE 20–80 %）和最后一次穿过的取法下**（2026-12-02，用户要求用新拟合窗的斜率重算并画出偏移线）：
  - HDPE 在 5 → 50 → 500 mm/min 下 σ_y 为 23.35 / 23.86 / 27.18，随速率单调上升；淬火的更低（HDPE 22.93 对 23.86，LDPE 4.91 对 6.22）。趋势与 D638 屈服点应力一致。
  - σ_y 是 D638 屈服点应力的 0.50（两个 LDPE）到 0.73–0.87（HDPE）。LDPE 屈服得早而缓，曲线在屈服应力的一半就离开弹性线。
  - 对窗口的敏感性：HDPE-4 ±2 % 以内，HDPE-2 5 %，LDPE-1 8 %，LDPE-2 18 %，HDPE-1 16 %（20–80 % 窗是弯曲段上的割线）。HDPE-3 只有 2 个点，结果没有意义。
  - 用户 2026-12-02 曾据此改报这组值，2026-12-07 按教授意见改回 D638 屈服点。这组值的局限（报告里若作对照讨论要提）：
    - 偏移量小于数据分辨率，交点靠相邻两行之间的线性插值定出。
    - HDPE-3 只有 2 个点，结果不可靠。
    - HDPE-1 对窗口敏感。
    - LDPE 只有文献屈服强度的一半左右，因为文献按屈服点给出（见上一节）。
- 第一个极大值就是 ASTM D638-14 的 yield point（A2.22，第一个零斜率点）。D638 的屈服强度默认就取它（A2.23），见「ASTM D638-14 要点」。
- A1.3 也写明：对没有线性段的材料，用拐点切线定偏移屈服点“may result in unacceptable error”。

### exp_4/figures/polymer/

`plot_polymer.py` 由 `plot_metal.py` 复制改写，保留脚手架的结构和风格。
- 线性拟合线和拟合文字一度都删掉（聚合物不报模量），2026-12-07 按用户要求照金属 `-1` 图的样式加回：拟合线（`SHOW_FIT_LINE`、`FIT_LINE_*`，`draw_fit_line()`）和拟合参数（`SHOW_FIT_TEXT`、`FIT_*`，`draw_fit_text()`）。
- 新增：曲线的 `overlays` 键（是否画拟合窗、拟合线等叠加元素）、`corrected_zero` 键（是否标 O' 与外推段）、`strengths` 键（是否标 σ_s 和 UTS）、线条曲线的 `marker`/`size`（每个数据点画标记），以及单曲线图的 `xlim`。

每个 run 两张图，都不画标题：
- **全程图** `stress_strain_<run>.svg`（2026-12-07 起不写 PDF）：曲线画到断裂点（载荷归零处，所以末端有一段落回零的线），并标出 O'、屈服强度 σ_s 和 UTS（用户 2026-12-07 要求；`SHOW_STRENGTHS`、`STRENGTH_*_LABEL`、`UTS_MARKER`，`draw_strengths()`）。
  - 图例依次为曲线、`Corrected zero point`、σ_s（或 σ_s = UTS）、UTS（仅 LDPE-2）、ε_f。
  - **O' 与外推段**（用户 2026-12-07 要求“标注方式和金属一样”）：与起始段图、金属图同一个 `draw_corrected_zero()`，原点处空心黑圈，曲线颜色的虚线从 O' 画到拟合行的最小应变，图例一项 `Corrected zero point`。
    - 由曲线的 `corrected_zero` 键控制，两种图都开；不再跟着 `overlays` 走。
    - 只有 HDPE-3（横轴到 60 %）看得出外推段；其余五张横轴到 280–1330 %，外推段落在曲线近乎竖直的起始段上，又是同色，只看得到圆圈，同金属 2-2。
    - 起始段图因此不变（改动前后逐像素相同，已核对）。
  - σ_s 是 D638 屈服点的应力，用空心黑菱形（与起始段图的 `Yield point` 同样式）。
  - UTS 在屈服点时（五个 run）共用这个菱形，图例写 “σ_s = UTS = 32.7 MPa”。只有 LDPE-2 的 UTS 在断裂前（at break），另用空心黑方块，图例分两行：“σ_s = 9.73 MPa”“UTS = 14.8 MPa”。
  - 数值取自 `calc_yield_point_polymer.strength_properties()`，3 位有效数字，与 summary 一致。
  - **数值写在图例里**，图上不加文字框。这与金属图不同：金属图按用户要求不标屈服应力数值，聚合物全程图是用户 2026-12-07 明确要求标注的。
  - **断裂点**（`SHOW_FRACTURE` + `FRACTURE_*`，`draw_fracture()`，用户 2026-12-07 要求）：画法同金属 `-2` 图，黑色 ×，图例写 ε_f。
    - × 画在断裂点，即载荷归零的那一行（2026-12-07 用户定，见「断裂点：载荷归零处」），所以落在应力约为 0 处、曲线最后那段下落线的底端。
    - 数值依次为 666 / 853 / 283 / 1090 / 71.1 / 1330 %（LDPE-1、LDPE-2、HDPE-1、HDPE-2、HDPE-3、HDPE-4；未修约 666.4 / 853.0 / 283.1 / 1090.7 / 71.1 / 1334.1），都从 O' 量起。改动前取最后受载行，为 666 / 852 / 280 / 1090 / 60.0 / 1330 %。
    - 图上所有数值（σ_s、UTS、ε_f）取 3 位有效数字（`VALUE_SIGFIGS`，教授 2026-12-07 的规定），≥ 1000 时照写全数（见「exp_4 报告：只报 3 位有效数字」）。
    - 应变取 `process_polymer.corrected_strain()`：HDPE-4 位移饱和，用外推后的 1333.7 %（记录轴），× 比曲线末点（记录值 1326.6 %）偏右约 3 pt，图上看不出来。
    - LDPE-2 的 UTS 方块在 847 %、14.8 MPa，× 在曲线落回零的底端，两者不再重叠。
    - 曲线的 `fracture` 键控制是否画，全程图开、起始段图关。
  - 拟合窗、拟合线等叠加元素不画（`overlays` 关）：在 0–1300 % 的轴上只有几个像素宽。
- **起始段图** `stress_strain_<run>_start.svg`：
  - 横轴从 −6 % 到 `x_max`：LDPE-1 为 50 %；LDPE-2 为 120 %，因为它的屈服点在 103 %；HDPE 都为 40 %（HDPE-1 原为 30 %，拟合窗加宽到 20–80 % 后矩形压到右下角图例，所以改为 40 %）。
  - 画拟合窗、线性拟合线、O' 与外推段，每个记录行画一个标记点，采样有多稀一眼可见。
  - **拟合参数**写在绘图区上方、取代标题，同金属 `-1` 图（28 pt 粗体，两行左对齐，文字块不参与布局，保存时用 `bbox_extra_artists` 纳入）。
    - 第一行是 E：应变按小数计的斜率，即 `elastic_fit()` 结果里的 `E`（= m × 100），单位 MPa，与金属图的 “E = 46.4 GPa” 同一含义。第二行是 R²。都取 3 位有效数字。符号原为 m，2026-12-07 按用户要求改为 E（`FIT_SYMBOL`）。
    - 依次为 101 / 73.0 / 283 / 225 / 167 / 209 MPa，R² 0.977 / 0.998 / 0.945 / 0.942 / 1.00 / 0.864（LDPE-1、LDPE-2、HDPE-1、HDPE-2、HDPE-3、HDPE-4）。
    - HDPE-3 只有 2 个点，R² = 1.00 没有意义。
    - 这个 E 就是 summary 第 1 行的值（2026-12-07 起 summary 也报）。
  - **不再标 D638 屈服点**（`SHOW_YIELD_POINT = False`，用户 2026-12-07 要求；代码保留）。屈服强度改在全程图上用 σ_s 菱形标出，`YIELD_*` 的标记样式仍给 σ_s 用。
  - **线性拟合线与外推段照金属 `-1` 图的画法**（用户 2026-12-07 要求）：
    - 拟合线是 `elastic_fit()` 的 σ = m·e + b，黑色虚线 3 pt，zorder 2.2，跨拟合窗内各行的最小到最大应变。
    - 外推段从 O' 画到拟合行的最小应变，即拟合线的起点，两者连成一条线。
    - 原先外推段画到窗口第一行的应变；HDPE-2 的台阶状数据里第一行不是应变最小的行，所以改成最小应变。
  - 图例依次为曲线、`Fit window`、`Linear fit`、`Corrected zero point`。
  - **0.2 % 偏移线已关掉**（`SHOW_OFFSET_LINE = False`，用户 2026-12-07 要求；代码保留）。
    - 来历：2026-12-01 改用 D638 屈服点时关掉过；2026-12-02 按用户要求用新拟合窗的斜率重新打开；2026-12-07 屈服强度定为 D638 后再次关掉。
    - 打开时是黑色虚线，从零应力画到 1.1 σ_y。在这些横轴上 0.2 % 应变只有 1–2.5 pt 宽（LDPE-2 的 120 % 轴上不到 1 pt），偏移线看上去几乎就是弹性线本身。

细节：
- **应变从 O' 量起**（同金属的做法），O' 来自 `calc_offset_yield_polymer.elastic_fit()`。
  - O' 依次为 2.18 / 0.64 / 0.84 / 0.10 / 3.26 / −0.45 %（LDPE-1、LDPE-2、HDPE-1、HDPE-2、HDPE-3、HDPE-4）。
  - HDPE-4 的 O' 为负，所以平移后它的数据从正应变开始，O' 在数据左边。其余的数据从负应变开始，最左为 HDPE-3 的 −3.26 %。
  - 起始段横轴下限固定为 −6 %，把 O' 和各曲线的起点都包进来。
  - 曲线从负应力起步（载荷零点取断裂后读数）。
- **横轴保持与金属一致**（用户 2026-12-01 决定）：应变为横梁位移 / L₀，从 O' 量起。这与 D638 Note 11 不同，D638 要求用夹距作分母的 nominal strain。
- **偏移线画到哪里**：σ_y 为 nan 时只画到第一个极大值的应变处，免得看上去像是与曲线相交（20–50 % 窗时的 HDPE-4 就是这样；现在六个都有交点）。
- **颜色**：ColorBrewer Dark2，对比度都 ≥ 3:1。dataviz 校验器显示，HDPE 速率组（HDPE-2、HDPE-1、HDPE-3）和两组淬火对照的颜色两两可分；六色全部两两比较时通不过，但每张图只有一条曲线，不受影响。

  | run | 颜色 |
  |---|---|
  | LDPE-1 | `#1f78b4` |
  | LDPE-2 | `#a6761d` |
  | HDPE-1 | `#d95f02` |
  | HDPE-2 | `#1b9e77` |
  | HDPE-3 | `#7570b3` |
  | HDPE-4 | `#e7298a` |

- **图例文字**：“LDPE, 50 mm/min”“Quenched HDPE, 50 mm/min”等，速率是名义值。
- **图例位置**见 `RUN_LAYOUT`。
  - 全程图：LDPE-1、LDPE-2、HDPE-3、HDPE-4 放下方居中（`lower center`），HDPE-1、HDPE-2 放右上。断裂点改为载荷归零处后，曲线末端落回零的那段和 × 都在右下角，原来放右下的四张会压到它们；左下、右上、上方居中、左上也都会压到曲线或标记，只有下方居中不压。
  - HDPE-3、HDPE-4 起始段的图例放左上，y 上限分别设为 55 和 45 MPa 给图例留位置。放右下会压到 HDPE-3 的拟合窗、HDPE-4 的打滑点。
    - 图例有五项时（2026-12-02 至 12-07，先是 `0.2% offset`，后是 `Yield point` 加 `Linear fit`），HDPE-4 曾设为 50 MPa。
    - 去掉屈服点后又是四项，改回 45 MPa。
  - 图例到各元素的最小间距：
    - 起始段为 21.7 pt（HDPE-2 的拟合窗），其余 ≥ 35.9 pt（HDPE-4 的曲线 49.4 pt、HDPE-3 的曲线 56.0 pt）。
    - 全程图为 25.2 pt（HDPE-2 的曲线：右上角图例的底边到 1000 % 附近的平台），其余 ≥ 36.3 pt（HDPE-3 的 O' 圆圈，计入圆圈半径；它的曲线 37.3 pt）。下方居中的四张，图例离 O' 和曲线最近。

### 韧性 U_T（聚合物，calc_toughness_polymer.py → toughness.dat）

- **算法**：做法同金属（`calc_toughness.py`），U_T = ∫σ dε，梯形积分，从第一行积到断裂点，单位 MJ/m³。D638 没有定义韧性。
  - 断裂点是载荷归零处（2026-12-07 起），所以积分包含最后受载行到断裂点之间载荷落回零的那一段（按梯形，即假定这段时间里载荷线性下降）。
  - 这一段依次贡献 0.034 / 0.080 / 0.059 / 0.001 / 0.845 / 0.259 MJ/m³。只有 HDPE-3 明显（6.5 %），因为它的最后受载行和断裂点相隔 11 % 应变。
- **应变**：用 `process_polymer.corrected_strain()`，即横梁位移 / L₀，HDPE-4 饱和的行按横梁速度外推，这一修正给 HDPE-4 加了 1.39 MJ/m³。
- **当前结果**：LDPE-1 71.40、LDPE-2 91.42、HDPE-1 47.45、HDPE-2 180.64、HDPE-3 13.88、HDPE-4 228.61 MJ/m³。改动前（积到最后受载行）为 71.36 / 91.34 / 47.39 / 180.64 / 13.04 / 228.35，报告值 LDPE-2 91.3 → 91.4、HDPE-3 13.0 → 13.9、HDPE-4 228 → 229。
- **核对**：
  - Simpson 积分与梯形积分大多相差 ≤ 0.03 %。HDPE-2 差 0.3 %（应变是台阶状），HDPE-3 差 2.5 %（只有 7 个点，末端是落回零的折线）。
  - O' 左边的行贡献的绝对值 ≤ 0.021 MJ/m³（LDPE-1 最大）。起始段是负应力，所以这部分可能为负。
- **注意**：横梁应变把夹具之间整段的伸长都算在 L₀ 上。LDPE-1、LDPE-2、HDPE-4 的横梁应变是标距实测伸长的 1.3–1.9 倍（见 %EL 一节）。差距若来自标距外的伸长，U_T 按标距体积算是偏大的；若来自断后回缩，则不偏大。

### 每个 run 的汇总（summarize_polymer.py → processed_data/polymer/summary/）

- **文件名**：`<run>_<材料>_<速度>mm-min.dat`，如 `HDPE-2_HDPE_not_quenched_5mm-min.dat`。材料名的转换规则同金属（`summarize_metal.material_slug()`）。
- **数据行**：每行依次为未修约值、报告值、`#` 后的量名、单位和来源。`np.loadtxt(..., comments="#")` 读出 5×2 数组，行序固定（与金属相同）：
  1. E：`calc_offset_yield_polymer.elastic_fit()` 的 `E`（MPa），描述里附拟合行数、应力范围、拟合窗和 R²（用户 2026-12-07 要求加入）；
  2. σ_y：D638 屈服点应力（教授 2026-12-07 确认；2026-12-02 至 12-07 曾用 0.2 % 偏移值）；
  3. UTS：D638 拉伸强度，标明 at yield 还是 at break（相对 D638 屈服点而言）；
  4. %EL：断后实测；
  5. U_T。
- **有效数字**：所有报告值和头部注记里的计算值一律 3 位，不带不确定度（教授 2026-12-07 定）。原先 %EL 按 0.01 mm 分辨率定位数（如 488.5 %）。
- **头部**写明：
  - 材料和速度，A₀、L₀ 和 Excel 行；
  - 0.2 % 偏移屈服强度（对照）和 O'，窗口上下移 0.1 时的范围（不是不确定度）；偏移线平行于 E 的弹性线，拟合窗和行数写在 E 那一行；
  - 每种条件只有 1 根，因此没有标准差；
  - 按第一行归零时强度要高多少（0.916–2.47 MPa）；
  - 应变是横梁位移 / L₀，E 和 U_T 都按它算；D638 要求用引伸计测模量（Note 11）；
  - %EL 与 D638 的差别、曲线法给出的上限值，以及三次断后读数；
  - LDPE-2、HDPE-1、HDPE-2、HDPE-3、HDPE-4 各有专属注记（`SAMPLE_NOTES`），HDPE-4 另注饱和修正量。
    - HDPE-3：E 是两点斜率（R² = 1 是必然的），E 和偏移值都不可靠。
    - HDPE-2、HDPE-4：拟合窗内有载荷突降（HDPE-2 在约 7 MPa 两次，HDPE-4 从 10.6 降到 7.07 MPa，可能是夹具打滑），所以 R² 较低（0.942、0.864）。HDPE-2 另注台阶状曲线穿过偏移线 6 次。LDPE-1 在 8.29 → 7.01 MPa 的突降在拟合窗以外。
- **模量 E**：2026-12-01 我按 D638 Note 11 定了默认不报；2026-12-07 用户要求加入，写作 E，与文献值的偏差由用户在报告里解释。
- **当前报告值**：

| run | E (MPa) | σ_y (MPa) | UTS (MPa) | %EL | U_T (MJ/m³) |
|---|---|---|---|---|---|
| LDPE-1 | 101 | 12.4 | 12.4（at yield） | 488 % | 71.4 |
| LDPE-2 | 73.0 | 9.73 | 14.8（at break） | 445 % | 91.4 |
| HDPE-1 | 283 | 32.7 | 32.7（at yield） | 280 % | 47.4 |
| HDPE-2 | 225 | 27.6 | 27.6（at yield） | 1020 % | 181 |
| HDPE-3 | 167 | 34.8 | 34.8（at yield） | 35.8 % | 13.9 |
| HDPE-4 | 209 | 26.5 | 26.5（at yield） | 692 % | 229 |

### 模量为什么偏低（金属与聚合物，2026-12-01 核对）

- **命名**：图、汇总和 `modulus.dat` 里一律写作 E（用户 2026-12-07 要求，偏差由用户在报告里解释）。本节为了区分，把横梁应变算出的值记作 E_app，E 指材料的真实模量。
- **计算本身没错**：用原始的载荷–位移斜率（kN/mm × L₀/A₀）独立重算，与脚本逐位一致。
- **参考值**：
  - 钢约 200 GPa。MatWeb 给 AISI 1018、A36 都是 200 GPa；1095 没查到，碳钢一般为 200–210 GPa。
  - LDPE 0.17–0.28 GPa（Callister 7th ed. Table 15.1，p. 526）。
  - HDPE 约 0.83–1.3 GPa。Young & Lovell 给 0.83 GPa，Dow 某牌号的割线模量约 1.3 GPa，Callister Table 15.1 给 1.06–1.09 GPa（2026-12-02 核实）。
- **金属**（横梁应变）：
  - `-1` 的 E_app 为 46.4 / 44.7 / 43.5 GPa，是参考值的 22–23 %。
  - 横梁的总柔度为 38.7–40.9 µm/kN，其中 50 mm 标距段（按 200 GPa 算）只有 8.7–9.0 µm/kN。其余 30–32 µm/kN 在标距以外：试样两端、夹具、机架。
  - `-2` 的 50–58 GPa 同理，标距段占 25–29 %。
- **聚合物**（共用弹性拟合，LDPE 10–50 %、HDPE 20–80 % 窗）：表观模量依次为 LDPE-1 101、LDPE-2 73.0、HDPE-1 283、HDPE-2 225、HDPE-3 167、HDPE-4 209 MPa，是参考值的 13–59 %。
  - **机架柔度可以忽略**：试样刚度只有 79–444 N/mm，加载链约 30 kN/mm，占比不到 2 %。
  - **原因一：应变的分母**。弹性阶段夹具之间的整段试样都在伸长，应变却除以 12–17 mm 的标距，所以 E_app ≈ E·L₀/L_eff。
    - LDPE 的窗只取直线段，反推 L_eff = 23–66 mm，与 Type IV 类试样（平行段 33 mm、夹距 65 mm）同一量级。
  - **原因二（HDPE）：拟合的是割线**。HDPE 的 20–80 % 窗跨过了弯曲段，斜率比参考值常用的初始切线小。
    - 例如 HDPE-1：20–50 % 窗为 398 MPa，20–80 % 窗为 283 MPa。
    - 所以 HDPE 反推的 L_eff 为 42–118 mm（HDPE-3 最大），两个原因分不开。
    - LDPE 用 20–80 % 窗时也是割线（42.0 / 44.3 MPa），2026-12-02 改为 10–50 %。
  - 窄窗下 HDPE-2、HDPE-4 的拟合被打滑和位移台阶破坏（R² 0.71、0.35，E_app 148、108 MPa）；20–80 % 窗把这些平均掉了（R² 0.94、0.86）。HDPE-3 两种窗都只有 2 个点。
  - 模量还随速率变化（D638 Note 5）。
- **强度不受模量问题影响**，因为只用到 F/A₀。D638 屈服点应力与参考值相符：
  - LDPE：参考 9.0–14.5 MPa（Callister Table 15.1），实测屈服点 9.73–12.4 MPa。
  - HDPE：参考 26.2–33.1 MPa（Callister）、Dow 牌号 28.3、32 MPa，实测屈服点 26.5–34.8 MPa。
  - 屈服点应力就是报告的屈服强度（教授 2026-12-07 确认）。作对照的 0.2 % 偏移值（LDPE 4.91–6.22、HDPE 22.9–27.2 MPa）低于这些参考值，因为参考值是屈服点的应力。
- **结论**：两类材料的模量都只能报“表观值”。要得到真实模量，E8 和 D638 都要求用引伸计。
- **试验机是 Instron 4206（150 kN）**（用户 2026-12-07 告知）。模量偏低不是型号问题，任何试验机用横梁位移算应变都一样：
  - Instron Community（2011，“How should I measure strain?”）：系统柔度来自机架、加载链（夹具、连接件、载荷传感器）和试样；试样柔度约为机架加加载链的 100 倍时，横梁位移才能当作试样变形；很硬的试样应一直用引伸计。没有引伸计时，先拉一根极硬的试样测出系统柔度，再从结果里扣掉。
  - 钢的标距段柔度只有其余部分的约 0.3 倍，远达不到；聚合物约为 70–380 倍（按加载链约 30 kN/mm 算），所以机器柔度对聚合物可以忽略。
  - 机架本身也不是主因：Instron 5980 系列的机架轴向刚度为 275 kN/mm（100 kN）、350 kN/mm（150 kN），即 2.9–3.6 µm/kN。4206 没查到公开值；即使只有 150 kN 型的 1/3，也不到多出的 30–32 µm/kN 的 30 %。大头在夹具、连接件、载荷传感器和试样两端，与表观模量随载荷升高一致。
  - 4206 本身工作正常：强度与文献相符，实测横梁速度与设定值相差 ≤ 0.3 %。

### 文献对照（2026-12-07 查；金属 2026-12-09 按用户要求只用权威源、工艺尽量一致重查；写报告时用）

金属（本实验和参考值都按 σ_y / UTS / %EL 的顺序；U_T 没有权威表值）：

| 样品（xlsx 标签） | 本实验 | 权威参考值（工艺） | 出处与核实情况 |
|---|---|---|---|
| 1018（White Cold Rolled） | 538 / 622 MPa / 11.7 % | 冷拔 1 in 圆棒：54 ksi（372 MPa）/ 64 ksi（441 MPa）/ 15 %（2 in），RA 40 % | SAE J1397（信息报告，**估计值，不是最低值**）。J1397 原文没拿到；数值和 “estimated values, not minimums” 取自 PMPA 文章对 J1397 的逐字引用（Free, *Production Machining*, 2011 年 5 月, p 5），已读原文 |
| A36（Black Hot Rolled，热轧） | 404 / 533 MPa / 24.8 % | ≥ 250 MPa（36 ksi）/ 400–550 MPa（58–80 ksi）/ ≥ 23 %（50 mm，板材和棒材；200 mm 为 ≥ 20 %） | ASTM A36/A36M 表 3，**规范的下限和范围，不是典型值**，三项都满足。核对的是旧版（-00a 等）复印件；现行版是 A36/A36M-19（BSI、ANSI 目录），其表 3 没拿到 |
| 1095 淬火 | 1730 / 1940 MPa / 2.88 % | 水淬 + 400 °F（205 °C）回火：152 ksi（1050 MPa）/ 216 ksi（1490 MPa）/ 10 %，RA 31 %，601 HB。油淬 + 400 °F：120 ksi（827 MPa）/ 187 ksi（1290 MPa）/ 10 %，RA 30 %，401 HB | *Machinery's Handbook* 31st ed.（2020）表 11b，p 423；数据来自 Bethlehem Steel 和 Republic Steel（ASM *Metal Progress* 1974 Databook）。**在线阅读器的文字层按列打乱，行是按顺序还原的，没对照页面图片（取图片的请求被权限拒绝），引用前要核对纸本** |

- 1095 那几行的还原依据：每组 5 个数随回火温度（400–1200 °F）单调下降；400 °F 时水淬高于油淬；油淬 400 °F 那行与 Callister 表 11.2(b) 1095 油淬回火范围的上端（凭记忆为 1280 / 830 MPa、10 %，未核对原书）一致。
- **没找到未回火 1095 的权威拉伸数据**：手册的回火温度最低 400 °F。本实验强度更高、%EL 更低，与回火更少或没回火、试样截面小（d = 6.0 mm）更容易淬透一致。ASM Alloy Digest CS-99 称 1095 淬透性低（water-hardening）。
- 1095 淬火前的基线（工艺不同）：SAE J1397-92 热轧 1095 为 460 / 830 MPa / 10 %，RA 25 %，248 HB（取自 J1397-92 复印件的搜索片段）。
- 1018 高于 J1397，因为 J1397 那行是 1 in 棒：PMPA 文章说，同样的拉拔量下棒越细，冷加工量越大，强度越高、塑性略降。它还见过 3/8 in 的 1018 抗拉强度达 80 多 ksi 的高端、屈服达 70 多 ksi 的高端（约 600 / 530 MPa），与本实验同一量级。PMPA 是行业协会，不是标准。
- %EL 偏低的一个原因：本实验 L₀/√A₀ ≈ 9.2–9.6，E8 标准 4D 圆试样约 4.5。E8 X1.4.4.1 说这个比值越小，伸长率越大。所以 A36 用更长的相对标距仍达到 ≥ 23 %。
- E：Callister 表 6.1 钢为 207 GPa。本实验的表观值不能比。
- U_T（2026-12-09 查）：标准和手册都不列拉伸韧性（它随标距比变，不是材料常数）；手册列的是 Charpy / Izod 冲击功（J），不能与 MJ/m³ 比。只能用上表参考值按梯形近似 ε_f·(σ_y + σ_u)/2 估：1018 61.0、A36 74.8（用规范下限，偏低）、1095 水淬 127 / 油淬 106 MJ/m³（205 °C 回火，数值取自待核对的还原行）。这是自己估的，不是文献值。本实验扣掉加载链弹性能后为 66.8 / 121 / 58.7 MJ/m³。
- 2026-12-07 用过的非权威来源（MatWeb、Quickparts、Missouri S&T 教学实验、AISC 出厂检验统计、供应商 compraco）已按用户要求不用。其中 Missouri S&T 的同工艺实验值（1018 冷精整棒 561 / 636 MPa / 10.4 %，A36 336 / 467 MPa / 28.2 %）可作非正式对照。

聚合物：

| 材料 | 本实验 | 参考值 |
|---|---|---|
| LDPE | σ_s 12.4 / 9.73 MPa，%EL 488 / 445 %，断裂应力 9.82 / 14.4 MPa | Callister 7th ed. Table 15.1：σ_y 9.0–14.5 MPa，TS 8.3–31.4 MPa，%EL 100–650 %，E 0.17–0.28 GPa；D638 Table 5 / 7 / 8（20 in/min）：屈服应力 10.6、13.1 MPa，断裂应力 11.0、12.1 MPa，断裂伸长 567、569 % |
| HDPE | σ_s 26.5–34.8 MPa，%EL 35.8–1020 %，断裂应力 3.63–22.0 MPa | Callister：σ_y 26.2–33.1 MPa，TS 22.1–31.0 MPa，%EL 10–1200 %，E 1.06–1.09 GPa；D638 Table 5（2 in/min）：28.3、24.3 MPa；Dow 两个牌号的 tensile strength at yield：28.3、32 MPa |

- Callister 的 TS 对塑性聚合物是断裂应力，应和 `yield_point.dat` 的断裂应力比。HDPE-1、HDPE-2 是慢慢撕裂的，只有 3.63、5.14 MPa。
- **D638 精密度表的测试速度**（2026-12-09 用 D638-22 英文提取版重新核对，数值同 D638-14）：
  - LDPE 两种材料都是 20 in/min（约 508 mm/min，本实验的 10 倍）：屈服应力 1544 / 1894 psi（10.6 / 13.1 MPa），断裂应力 1592 / 1750 psi（11.0 / 12.1 MPa），断裂伸长 567 / 569 %。
  - HDPE 两种材料都是 2 in/min（约 51 mm/min）：屈服应力 4101 / 3523 psi（28.3 / 24.3 MPa）。HDPE 不在断裂应力、断裂伸长的表里。
- **趋势参考（2026-12-09 查，都已读原文；同一文献内部对比，只比相对变化，不比绝对值）**：
  - 速率：Amjadi & Fatemi, *Polymers* 2020, 12 (9), 1857, DOI 10.3390/polym12091857。HDPE 按 D638 / ISO 527 测试，视频引伸计，应变速率 0.0006 / 0.006 / 0.06 s⁻¹（每级 10 倍，同本实验）。拟合式（Table 1）每增加一个数量级，S_u 升 2.68 MPa、E 升 192 MPa，到 UTS 的应变随速率增大而减小。按拟合式算 23 °C 下：S_u 为 20.0 / 22.7 / 25.3 MPa，E 为 1050 / 1250 / 1440 MPa。它的 S_y 是 0.2 % 偏移值，和本实验的屈服点不可比；S_u 才是。本实验名义应变速率（横梁速度 / L₀）约 0.0068 / 0.059 / 0.55 s⁻¹。
  - 淬火 HDPE：Xiang 2017 Table 4（与 DSC 参考同一篇），ISO 527。E 和 σ_y 用引伸计、5 mm/min；σ_b 和 ε_b 用 50 mm/min。SC → RC：E 901 → 807 MPa（−10.4 %），σ_y 25.0 → 22.8 MPa（−8.8 %），σ_b 27.9 → 36.4 MPa（+30.4 %），ε_b 907 → 1148 %（+26.6 %）。方向与本实验一致。
  - 淬火 LDPE：Dadache 2025 图 1–3，D638-72，10 mm/min，没有屈服应力。图是位图，按坐标轴刻度逐像素量柱高，误差约 ±1 %。空冷 → 15 °C 水淬：E 376 → 422 MPa，σ_b 11.5 → 11.2 MPa，ε_b 428 → 340 %。与本实验只有 %EL 下降一致，E 方向相反。
  - 拉伸韧性：这些文献都没有报。
  - **教授 2026-12-09 的说明（取代下面“只留四行、50 mm/min 附近”的做法）**：
    - 参考值的应变速率不必和 5 / 50 / 500 mm/min 一致，但要有 3 个从小到大、数量级相近的速率。Amjadi 的 0.0006 / 0.006 / 0.06 s⁻¹ 满足；按其式 (1) ε̇ = 0.0351 mm⁻¹ × δ̇，约合横梁 1 / 10 / 100 mm/min。
    - 韧性可以报冲击韧性，也可以报应力–应变曲线积分的韧性，但一张表内口径要一致。
  - **冲击韧性（2026-12-09 查）**：
    - HDPE：Cerrada, Benavente & Sierra, *Polym. J.* 2001, 33, 270–276, DOI 10.1295/polymj.33.270（开放获取，已读原文）。按 ISO 1872-2 压塑、3.85 mm 片。Table II 原样 / 100 °C 退火 500 h：
      - Charpy 缺口冲击（ISO 179）23 °C 为 28 / 90 kJ/m²，−30 °C 为 25 / 47 kJ/m²；
      - 拉伸按 ISO 527、50 mm/min：模量 890 MPa（原样），屈服 22 / 23 MPa，断裂伸长 750 / 785 %。
      - 退火反而大幅提高冲击强度，作者自己称为反常。这是长时间空气中退火，不是淬火对比。
    - 淬火 HDPE：只有 Latreche 2019（IISTE，期刊质量存疑；文中 HDPE 密度写作 0.923，与 HDPE 不符）。无缺口 Izod（ASTM D256）：退火 12.3 kJ/m²，二次淬入 0 °C 水 18.1 kJ/m²，80 °C 水 15.2 kJ/m²。缺口值只在图里。测法与 Cerrada 不同，不能放进同一列。
    - LDPE、淬火 LDPE：没找到冲击数据。
    - 结论：凑不出口径一致的冲击韧性列；参考文献也都没报积分韧性。
    - 其他冲击数据：Latreche 图 2 缺口 Izod（逐像素读）：退火 3.13 kJ/m²，未处理（熔体空冷）5.87，二次淬入 0 °C 水约 7.0，20 °C 水约 6.07。Akdoğan 2020（见下）的缺口 Izod：HDPE 8.5 kJ/m²，LDPE 不断（no break）。
  - **Table X+2b 补全（2026-12-09，用户允许同一材料的数据来自不同文献；韧性改用积分口径）**：韧性一律是我们从文献的代表性工程应力–应变曲线积分到断裂得到的（MJ/m³），与 Table X+2 同口径，误差约 ±5 %。
    - 速率三行：Wang 等, *npj Mater. Degrad.* 2025, 9, 54, DOI 10.1038/s41529-025-00606-6。注塑 HDPE，ISO 527-2，标距 60 mm，0.6 / 6 / 60 mm/min。从图 5b 逐像素读：屈服 18.6 / 22.3 / 26.3 MPa（= UTS），断裂应变 464 / 766 / 约 85 %，积分韧性 50.4 / 110 / 9.4 MJ/m³。E 取 Amjadi 拟合（相近速率）。原文写“速率越高断裂伸长越小”，但它自己的图里 0.6 mm/min 的断裂伸长小于 6 mm/min。
    - HDPE / 淬火 HDPE：积分 Xiang 2017 图 9 的黑色实线（SC）和虚线（RC），得约 199 / 285 MJ/m³，曲线终点 938 / 1161 %，与表 4 的 907 ± 58 / 1148 ± 47 % 吻合。
    - LDPE：Akdoğan, *Eur. J. Tech.* 2020, 10 (1)（DergiPark），注塑，ASTM D638 Type IV，50 mm/min（与本实验同型号、同速度）。图 14 是矢量图，直接取坐标积分：LDPE 15.6 MJ/m³（断裂 208 %，最大 8.26 MPa），HDPE 227 MJ/m³。它表 3 的韧性 1.6 / 23.1 标作 J/mm³，单位有误，实为 ×10 MJ/m³。表 3 的 LDPE：拉伸强度 7.7 MPa、模量 102 MPa、断裂伸长 208 %。
    - LDPE 的 σs 用 D638 精密度表的 10.6–13.1 MPa。淬火 LDPE 的 σs 和韧性没找到。
    - 淬火 LDPE 又查了一轮（2026-12-09），仍没有：
      - 拿不到全文的：Popli & Mandelkern 1987（Wiley 付费）、DTIC 的聚乙烯力学性能报告（403）、KFUPM 茂金属 PE 学位论文（要登录）。
      - 材料不对的：Jordens 等 2000 *Polymer* 41, 7175（淬火 / 缓冷对比，但是线性茂金属 PE）、LDPE/LLDPE/EPDM 三元共混物、流延膜冷辊温度的专利（都是共混物）。
      - 如果用户从学校图书馆下到 Popli & Mandelkern 1987 放进 exp_4/，可以从中取支化 PE 淬火样品的屈服应力。
    - **Popli & Mandelkern 1987 已下载**（exp_4/ 下的 PDF，*J. Polym. Sci. B* 25 (3), 441–483, DOI 10.1002/polb.1987.090250301，已读原文）。
      - 条件：F–I 是高压自由基法支化 PE（即 LDPE），约 0.5 mm 压塑片。“淬火”是熔体移入 −78 °C 恒温浴（I 为 −128 °C）；“缓冷”是模具自然冷却 2–3 h。哑铃试样标距 2.54 cm、宽 0.63 cm，室温，2 cm/min（20 mm/min）。λ_B 是断后量的 2 mm 墨点间距之比（约 10 根平均）；断裂应力是断裂力除以断后截面积（真应力）。
      - 表 III 的单位是 ×10⁴ kPa（= ×10 MPa）。缓冷 → 淬火：

        | 样品 | 屈服应力 (MPa) | 模量 (MPa) | λ_B | 真断裂应力 (MPa) | 结晶度 ΔH (%) |
        |---|---|---|---|---|---|
        | F | 12.4 → 7.6 | 267 → 138 | 6.1 → 5.0 | 83 → 79 | 47.1 → 46 |
        | G | 7.9 → 5.9 | 172 → 96.5 | 6.7 → 7.5 | 77 → 91 | 41.5 → 37 |
        | H | 10.5 → 7.4 | 210 → 103 | 5.3 → 5.4 | 89 → 86 | 34 → 32 |
        | I | 7.2 → 5.2 | — | 5.3 → 5.6 | 75 → 95 | 41 → 38 |

      - 淬火使屈服应力降低 25–39 %（本实验 −22 %），模量约减半。
      - 韧性：图 1(e) 是样品 G 缓冷（虚线）和淬火（实线）的力–伸长曲线（扫描位图，逐像素读）。
        - 面积分别约 254 和 195 lbs·cm，比值 0.77，与力的标度无关（图注说力已换算到相同初始截面）。
        - 换算成 MJ/m³ 时，力的标度取缓冷样品的屈服点（14.4 lbs ↔ 7.9 MPa），应变取伸长 / 2.54 cm，得约 55 和 42 MJ/m³。改用淬火样品的屈服值定标度，结果会高约 38 %，所以绝对值的误差约 ±30–40 %。
      - 由表 III 导出：%EL = (λ_B − 1) × 100，工程断裂应力 ≈ 真断裂应力 / λ_B（设颈部体积不变）。G 为 570 → 650 %，11.5 → 12.1 MPa。
      - 样品 F 的力学数值与本实验 LDPE 最接近（屈服 12.4 MPa、%EL 510 %），但它没有曲线；G 的结晶度更接近，而且有曲线。
  - **Table X+2b 定稿（2026-12-09）**：
    - 来源：速率三行用 Wang 2025（E 用 Amjadi）；HDPE 两行用 Xiang 2017；LDPE 两行改用 Popli 样品 G，Dadache、Akdoğan 和 D638 的 LDPE 数据不再进表（DSC 参考表仍用 Dadache）。
    - 格式：引用写成 [1]–[4]（Wang、Amjadi、Xiang、Popli），由用户在 EndNote 里重新编号。备注用上标字母（说明来源和条件）和符号（说明单个数值）。
  - **用户 2026-12-09 定：Table X+2b（聚合物力学参考值）只留 HDPE、淬火 HDPE、LDPE、淬火 LDPE 四行，取 50 mm/min 附近的数据。**（已被上面教授的说明取代，见那一条）
    - HDPE 两行用 Xiang 2017，UTS（断裂应力）和 %EL 是 50 mm/min；E 和 σs 只有 5 mm/min 的，表中加注。
    - LDPE 两行用 Dadache 2025，只有 10 mm/min，是找到的最接近 50 mm/min 的 LDPE 淬火对比数据，表中加注。
    - 没找到 50 mm/min 下的 LDPE 淬火对比（2026-12-09 又查了一轮）。查到但没采用的：
      - Xu 等 *Polymers* 2016, 8, 77（DOI 10.3390/polym8040077）：57 mm/min，D638 Type V。它的 “LDPE” 屈服约 41 MPa、模量约 906 MPa，远超 LDPE 的常见范围（Callister 9.0–14.5 MPa、170–280 MPa），材料可疑。
      - LDPE/石墨烯薄膜（*Polymers* 2017, 9, 11）：0.1 mm 薄膜，按 ISO 37-2 测，没写速度，力学数据只在图里。
      - 厂商数据表（ISO 527-2，50 mm/min）有单一牌号的值，但没有淬火对比，也没读原表。
- **速率**：HDPE 屈服应力随 ln(应变速率) 线性上升（Scientific Reports 2017，缺口 HDPE）。本实验 5 → 50 → 500 mm/min 为 27.6 → 32.7 → 34.8 MPa，方向一致。
- **淬火**：PE 的屈服应力主要由结晶度（片晶厚度）决定。经典文献是 Popli & Mandelkern, J. Polym. Sci. B 25, 441 (1987)，只核实了书目信息。本实验淬火样品更低，DSC 结晶度也是淬火的更低（见「exp_4/dsc/ 的 DSC 数据」）。
- **淬火对各性质的影响**（2026-12-07 分析，写报告讨论时用）：
  - Callister 7th ed. 原文（已核实）：§15.7（pp. 535–538）弹性变形先是非晶区链段伸展，模量是晶区与非晶区的组合；塑性变形 Stage 3 片晶内链滑移、片晶倾转，Stage 4 晶块从片晶分离、由系带链相连，Stage 5 晶块和系带链沿拉伸方向取向（drawing）。§15.8（p. 539）PE 结晶度从 0.3 增到 0.6，模量约升一个数量级；结晶度越高强度越高、越脆。§15.8 Heat Treating（p. 540）退火提高结晶度和晶体尺寸、完善程度，使模量、屈服强度升高、延性降低，与金属相反。
  - 快冷冻结更多系带分子（Klein & Briscoe, Nature 266, 43, 1977）；但薄片晶对系带分子的锚固较弱，淬火增韧不是无条件的（Cho & Register, Macromolecules 2022）。大应变下的应力来自晶块滑移碎裂和缠结非晶网络的熵弹性，两者比重随结晶度变（Hiss 等, Macromolecules 32, 4390, 1999）。
  - DSC 峰温按 Gibbs–Thomson 粗估 HDPE 片晶厚度：34 → 23 nm（T_m⁰ 141.5 °C）或 22 → 17 nm（145.5 °C），σe 90 mJ/m²、Δh 2.93×10⁸ J/m³。LDPE 熔点受支链影响，不这样换算。
  - **%EL/ε_f 与拉满后的硬化程度对应**：HDPE 50 mm/min 0.99（冷拉中撕裂，无硬化）、HDPE 5 mm/min 0.94（硬化 ×1.21）、LDPE 0.73（×1.22）、淬火 LDPE 0.52（×1.75）、淬火 HDPE 0.52（×1.76）。硬化 = 屈服后最低应力到之后最高应力之比。硬化反映缠结网络储存的熵弹应力，断后可回缩；但颈缩越过标距线也给出同一规律，两者分不开。
  - 所以 HDPE 淬火后 %EL 增大（ε_f ×4.7 压过保留比例 0.99 → 0.52），LDPE 反而减小（ε_f 只 ×1.28，保留比例 0.73 → 0.52）。LDPE 的差别不大：断后拉伸比 5.88 对 5.45，三次读数 473–502 % 对 422–468 %，原始标距 13.79 对 17.22 mm。
  - 未淬火样品是表中的 “Rec”（含义未确认，可能是 as-received），冷却历史未知，讨论时按 DSC 给出的结构差别说，不要说成“缓冷”。

### ASTM D638-14 要点（2026-12-01 通读 [exp_4/D638.38935.pdf](exp_4/D638.38935.pdf)）

条款号都是 D638-14 的。

**各项性质怎么算**
- **应力**：名义应力 = 载荷 / 标距段原始最小截面积（§11.2、A2.19）。颈缩或高伸长材料，屈服点之后的名义应力“可能没有意义”（Note A2.8）。
- **toe 补偿必做**（§11.1、附录 A1），除非能证明 toe 是材料的真实响应。
  - 有线性段：把线性段延长到零应力，交点即 corrected zero-strain point，所有应变和偏移量都从这里量（A1.2）。
  - 没有线性段：在拐点处作最大斜率的切线，与应变轴的交点为修正零点 B′（A1.3）。
- **拉伸强度** = 最大载荷 / A₀，取 3 位有效数字（§11.2）。
  - 最大值在屈服点时叫 tensile strength at yield，在断裂时叫 tensile strength at break（A2.18，Fig. A2.3）。
  - 另一个点如果适用，也算出来，叫 tensile stress at yield / at break。
- **屈服**：
  - 屈服点是第一个“应变增加而应力不增加”的点（A2.22）。只有出现零斜率点的曲线才算有屈服点（Note A2.9）。
  - 屈服强度“除非另有规定，就是屈服点的应力”（A2.23）。
  - 偏移屈服强度（A2.6）适用于屈服区渐弯的材料（Note A2.4）。偏移量要注明，示例用的是 0.1 %。
  - A1.3：对没有线性段的材料，用拐点切线定偏移屈服点“may result in unacceptable error”。
- **模量**：初始线性段斜率（§11.4），3 位有效数字。
  - 必须用 B-2 级引伸计（§5.2.1、§10.3）。
  - 没有比例段时报割线模量，从 B′ 量起（§11.5）。
- **伸长**：
  - percent elongation 用引伸计读“断裂那一刻”的标距变化（§11.3.1；A2.25 的 L_u 是断裂瞬间的标线距离）。伸长大于 20 % 时，任何误差在 ±10 % 以内的方法都可以（§5.2.3），包括手持尺跟读（Note 12）。
  - 只有标距内变形均匀时才报伸长率。**标距内出现颈缩等不均匀变形时，改报 nominal strain**：夹具间距的变化 / 原始夹具间距，仅有定性意义（§11.3、§11.3.2）。
  - Note A2.2：颈缩材料屈服后的伸长值只有定性意义，因为不能保证颈缩覆盖两条标距线之间的全长。
- **Note 11**：“The change in jaw separation is never to be used for calculating modulus or elongation.”
- **试样数与报告**：
  - 每个样品至少 5 根（§7.1），报平均值和标准差（标准差取 2 位，§11.6–11.7）。
  - 断在平行段外的试样作废重测（§7.3）。
  - 没有 C 级引伸计时，报告要写明所用的测量技术和计算方法（§12.1.8）。
- **速度**：Table 1 给 Type I/II/III/IV 的速度是 5 / 50 / 500 mm/min。选能在 0.5–5 min 内拉断的最低速度（脚注 A）。
- **横梁位移与标距内应变的差别**：两者的速率可能相差很大（Note 2）。Table 1 脚注 C 说，平行段在标距以外的部分和过渡圆弧也在伸长。
- **夹持**：要尽量防止打滑（§5.1.3.3、§10.2）。
- 标准里没有韧性。

**Type IV 试样**（Fig. 1）：宽 6 mm、平行段 33 mm、标距 25 mm、夹距 65 mm；模塑试样厚 3.2 ± 0.4 mm（脚注 A）。脚注 J：高伸长聚合物的夹距取决于所用夹具。
- 本实验试样宽 6.0–6.9 mm、厚 2.8–3.3 mm，速度 5 / 50 / 500 mm/min，最接近 Type IV，但标距线只画了 12–17 mm，试样类型也没有记录。
- 若是 Type IV，L_drawn 的 18.5 / 32.2 / 28.7 mm 都不超过平行段的 33 mm。

**Table 5–8 循环试验的 PE 数据**（可作量级对照）：
- 屈服应力：LDPE 10.6、13.1 MPa（20 in./min），HDPE 28.3、24.3 MPa（2 in./min ≈ 50 mm/min）。
- 屈服伸长（引伸计）：LDPE 17.0 %、14.6 %，HDPE 9.27 %、9.63 %。
- 断裂伸长：LDPE 567 %、569 %。

**与 D638 的差别及用户的决定**（2026-12-01）：
1. **屈服强度**：按 D638 取屈服点应力（`calc_yield_point_polymer.py`），3 位有效数字，教授 2026-12-07 确认。2026-12-02 至 12-07 曾改用 0.2 % 偏移法，现只作对照。
   - D638 允许偏移屈服强度（A2.6），但默认是屈服点（A2.23），且要注明偏移量。
   - A1.3 提醒，没有线性段的材料用偏移法“may result in unacceptable error”。
2. **%EL**：用户决定继续报断后实测 %EL。它的两条路线都不是 D638 规定的量：
   - 横梁 / L₀ 被 Note 11 排除。
   - 断后量的标距已含回缩，不是“断裂那一刻”的值。
   - 六个试样都颈缩了，D638 要报的是 nominal strain at break，需要原始夹具间距，本实验没有记录。
3. **图的横轴**：用户决定暂时与金属一致（横梁 / L₀，从 O' 量起）。按 Note 11 这不能当作伸长，D638 要求用夹距作分母的 nominal strain。
4. **有效数字**：聚合物强度已改为 D638 的 3 位（`yield_point.dat` 与 `offset_yield.dat`）。
5. **修正零点**：没有线性段时，A1.3 用拐点处的最大斜率切线。现行按聚合物取回归窗：
   - LDPE 10–50 %，只含直线段（用户 2026-12-02 要求下调）；
   - HDPE 20–80 %（用户 2026-12-01 要求加宽）。它比最大斜率切线平，所以 O' 偏左，HDPE-1 比 20–70 % 窗偏左 1.3 个百分点。
6. **三项数据处理 D638 都没有直接规定**：
   - 载荷零点：§5.1.5 把载荷定义为“试样承受的拉伸载荷”，断裂后零点与之一致。
   - 断裂点：只说取断裂那一刻（§10.6、§11.3.1.2、A2.8.1），没有给判据。用户 2026-12-07 定为断开后载荷归零的那一行，见「断裂点：载荷归零处」。
   - 位移饱和：§5.1.7 要求横梁位移指示 ±10 %，饱和段不满足，外推是自行处理。

**D638-22 与 D638-14 的差别**（2026-12-09 对照 [exp_4/ASTM_D638-22.pdf](exp_4/ASTM_D638-22.pdf) 全文逐句核对；该文件左半页是英文原文、右半页是中文译文，只比了英文。`ASTM-D638-22-en.pdf` 是官网 4 页预览）：
- 标准自己的 Summary of Changes 只有一条：“Revised Sections 3, 13, and A3.12.”
- §3：术语改为按 D883、附录 A2 定义，精密度相关术语按 E456（措辞）。
- §13（精密度和偏差）：按 E691 格式重写了 1984、1988 两次实验室间试验的说明，删去 Ir/IR 的解释段（原 13.1.4.x）和泊松比重复性表 Table 11，新增 13.3（精密度表不能用于判定合格）和 13.4（按 E2935 做等效性检验）。Tables 1–10 的数值逐个核对过，完全相同。
- A3.12（泊松比附录）：删去重复性数据 Table A3.1，“round-robin” 改为 “interlaboratory”。
- 编辑性：§1.6 安全声明加了 environmental，新增 §1.7 和 A3.1.4 的 WTO/TBT 声明，§2 更新 D1822、E4 的标题并新增 E456、E2935，§7.2 和 A3.7.2 的 “principle” 改为 “principal”。
- **我们用到的条款全部未变，条款号也没变**：§4 Note 2/5、§5.1.6、§5.1.7、§5.2、§6 和 Fig. 1、§7.1、§8 Table 1、§10.6、Note 11/12、§11.2–11.7、附录 A1、A2.6、A2.8.1、A2.17.1、A2.18、A2.22、A2.23、Note A2.9。所以数据处理不受影响，报告引哪一版都可以；引 D638-22 时 DOI 为 10.1520/D0638-22（2022-07-01 批准）。

## exp_4/dsc/ 的 DSC 数据（用户在 TA Universal Analysis 里分析）

- **文件**：四个 TA Q2000 原生文件（只读），外加 `HDPE_rec.emf` 和 `crystallinity.pdf`（用户的 TA 分析图，彩色）。[exp_4/figures/DSC.svg](exp_4/figures/DSC.svg) 是同一组图的黑白版，嵌入四张 JPEG，加了标注文字。
  - 原生文件格式同 exp_1 的 TMA 原生文件：UTF-16LE 头部，以 CR LF + 0x000C 结束，再跟 1 个字节的通道数，之后是 float32 行主序数据。
  - 5 个通道：Time (min)、Temperature (°C)、Heat Flow (mW)、Heat Capacity (mJ/°C)、Purge。热流除以头部 `Size`（mg）得 W/g。
- **方法**：只有一步 `Ramp 10.00 °C/min to 160.00 °C`，没有平衡段，所以每次从炉腔当时的温度开始升温。

| 文件 | 头部样品名 | 质量 (mg) | 起始温度 | 外推起始 | 峰温 | ΔH_m (J/g) | 结晶度 |
|---|---|---|---|---|---|---|---|
| `HDPE_rec.002` | HDPE1 | 3.9 | 5.3 °C | 125.67 °C | 133.99 °C | 173.5 | 59.2 % |
| `HDPE_Quenched.003` | HDPE4 | 2.5 | 39.7 °C | 123.10 °C | 130.54 °C | 161.3 | 55.1 % |
| `LDPE_rec.002` | LDPE1 | 2.8 | 39.9 °C | 105.10 °C | 112.20 °C | 117.1 | 40.0 % |
| `LDPE_Quenched.002` | LDPE2 | 1.9 | **83.7 °C** | 98.42 °C | 108.28 °C | 78.67 | 26.8 % |

- **用户的 TA 分析**（Integrate Peak，线性基线），图上有两条直线：
  - **积分基线**（PDF 里的红线，两端带短竖线）：曲线与它围成的面积是 ΔH_m。结晶度 = ΔH_m / 293 J/g（由图上数字反推，用户用的 100 % 结晶 PE 熔融焓）。
  - **切线**（黑色斜线）：熔融峰前沿最陡点（拐点）的切线，与基线的交点是外推起始熔融温度（ASTM D3418 的 T_eim）。它不影响 ΔH_m 和结晶度。
  - 复算（2026-12-07，用原生文件）：导数按约 1 °C 平滑后取最陡点，四个外推起始温度都与 TA 的值相差 ≤ 0.06 °C；不平滑时相差 0.3–1.4 °C。面积按从图上读的积分上下限算，差 ≤ 0.6 J/g；峰温一致。
- **物理意义**：
  - 纯物质熔化时样品温度停在 T_m，传感器温度继续上升，热流与两者之差成正比，所以前沿是直线，外推到基线处正好是 T_m。也就是说，外推起始温度扣掉了热滞后，基本不随质量和升温速率变；DSC 校温（铟等）用的就是它。
  - 聚合物熔融是宽峰，因为片晶厚度有分布（Gibbs–Thomson）。所以外推起始温度只是一个可重复的约定点，实际熔融早得多：HDPE 约 60 °C、LDPE 约 45 °C 就偏离基线。聚合物一般以峰温作熔点。
  - 淬火样品的外推起始温度、峰温和结晶度都更低，说明片晶更薄、更不完善，与拉伸屈服应力更低一致。
- **⚠ 淬火 LDPE 从 83.7 °C 开始升温**：低于约 84 °C 就熔化的晶体，在记录开始前已经熔掉，这部分熔融焓没有测到。
  - 未淬火 LDPE 在 85 °C 以下的熔融焓有 26.5 J/g，占其面积的 23 %。
  - 所以 26.8 % 是下限。在同一温区（85 °C 以上，用未淬火 LDPE 自己的基线）比较，未淬火为 30.7 %，淬火为 26.8 %。
  - HDPE 两个积分下限不同（60.4、70.9 °C）没有影响：未淬火 HDPE 在 60.4–70.9 °C 之间只有 0.19 J/g。
- **参考值**（2026-12-09 查，已读原文的标“已核”）：
  - 熔点：Callister 7th ed. Table 15.2（p. 547）LDPE 115 °C、HDPE 137 °C；同页说表中熔点“near the high ends”of the melting ranges（已核）。
  - 平衡熔点 414.6 ± 0.5 K（141.5 °C），100 % 结晶 PE 的熔融焓 4.1 ± 0.2 kJ/mol（每个 CH₂，约 292 J/g）；熔体结晶的 PE 结晶度从 40 % 到接近 100 %，低结晶度的通常是支化分子（Gaur & Wunderlich, *J. Phys. Chem. Ref. Data* 1981, 10, 119–152, DOI 10.1063/1.555636，已核）。293 J/g 对应 4.11 kJ/mol（TA 的应用说明 TN048 用这个值，网站拒绝下载，只见搜索摘要）。这就是 293 J/g 的出处。
  - 淬火对比：Rigaku 应用说明 B-TA1046（厂商资料，不是手册）用 290 J/g，两种 HDPE 原样 65.3 / 63.8 %、快速淬火 63.9 / 61.1 %、缓冷 69.7 / 66.5 %，熔融焓 177–202 J/g（已核）。
  - 淬火 LDPE：用户提供的 [exp_4/10.22063_poj.2025.35741.1368.pdf](exp_4/10.22063_poj.2025.35741.1368.pdf)（Dadache, Rouabah & Rahem, *Polyolefins J.* 2025, 12 (4), 241–250），已读原文。
    - 条件：Repsol Alcudia 2202F（Tm 111 °C，0.92 g/cm³），170 °C 压塑 3 mm 板，从熔体淬入 −25 °C 防冻液、15 °C 水或空气；部分 15 °C 水淬样品再在 80–110 °C 退火 3 h。DSC 50–200 °C、10 °C/min，ΔH100 = 293 J/g（引的是二手文献 [18, 19]，所以 293 J/g 仍应引 Gaur & Wunderlich）。
    - 表 2（三种淬火）：Tm 111.9–113.8 °C，ΔHm 128.7–131.0 J/g，Xc 44–44.7 %，T_onset 100.7–103.8 °C；淬火介质对结晶度几乎没影响，−25 °C 的 Tm 反而最高。100 °C 退火为 114.1 °C、135.1 J/g、46.1 %。
    - 图 1–3（位图，逐像素量柱高，约 ±1 %）：−25 °C、15 °C 水、空冷依次为 E 360 / 422 / 376 MPa，断裂应力 10.7 / 11.2 / 11.5 MPa，断裂伸长 455 / 340 / 428 %；110 °C 退火为 648 MPa、13.5 MPa、53 %。
    - 与本实验对照：本实验淬火 LDPE 的结晶度降幅（同温区 30.7 → 26.8 %）比论文大，熔点也降了 4 °C，论文不支持后者；它没有未淬火的对照组，品级也不同。
    - 论文正文说 −25 °C 淬火得到 “mostly amorphous structure”，与它自己的 44 % 结晶度矛盾，引用时只引数据。
  - 淬火 HDPE 的熔点：Xiang, Guo, Kumar, Chen & Harkin-Jones, *Mater. Test.* 2017, 59 (2), 136–147, DOI 10.3139/120.110974（QUB 仓库的同行评审版，已读原文；用户已引的 Xiang 2015 AIP 是同组的会议版，出版社网站拒绝下载）。
    - 条件：未填充 HDPE（ExxonMobil HTA-108，0.961 g/cm³，MFI 0.7），200 °C 压塑 1 mm 板 5 min，缓冷 20 °C/min（SC）或快冷 300 °C/min（RC）；DSC 7–10 mg、10 °C/min，ΔH100 = 293 J/g（引 Wunderlich, *Macromolecular Physics* Vol. 3, 1980）。
    - 表 2 第一次升温：SC 为 Tm 133.9 ± 0.2 °C、Xc 74.0 ± 1.9 %；RC 为 132.8 ± 0.2 °C、66.5 ± 2.5 %（XRD 为 71.5 / 65.8 %）。第二次升温消除了热历史，两者无差别（134.1 / 134.8 °C）。
    - 与本实验对照：熔点几乎重合（134 / 131 °C）；结晶度绝对值不同（品级不同），降幅 7.5 个百分点，本实验 4.1。
  - 未淬火 LDPE 的 ΔH 和结晶度：Zhou, Wang, Zhang, Zhang & Li, *Materials* 2019, 12 (17), 2657, DOI 10.3390/ma12172657（开放获取，已读原文）。LDPE LD200BW（0.918 g/cm³），DSC 5–7 mg、10 °C/min，先熔融消除热历史、10 °C/min 冷却后第二次升温：Tm 108 °C、ΔHm 113.5 J/g、Xc 38.73 %（293 J/g）。同表 HDPE 只有 125 °C、51.2 %，偏低，不用。
    - 没采用的：Leyva-Porras 等 *Polymers* 2021（注塑级 LDPE 原料 ΔH 42.8 J/g、Tm 107.1 °C，ΔH 异常低，同文 XRD 结晶度又是 29.8–33.9 %，自相矛盾）；Moyses 2004 *Polym. J.*（全文拿不到）。
  - 外推起始温度没有手册参考值（ASTM D3418 只规定取法）；上面 Dadache 论文的 T_onset 可作量级对照。
  - **用户 2026-12-09 定：DSC 参考值表统一口径**，只用同一种测法的数据：第一次升温、10 °C/min、ΔH100 = 293 J/g、控制冷却的压塑片。
    - HDPE / 淬火 HDPE 取 Xiang 2017 的 SC / RC（134 / 133 °C，74.0 / 66.5 %）。ΔH 由 Xc × 293 J/g 反算（217 / 195 J/g），表中加注；没有起始温度。
    - LDPE / 淬火 LDPE 取 Dadache 2025 的空冷 / 15 °C 水淬（起始 104 / 101 °C，峰 112 / 112 °C，131 / 129 J/g，44.7 / 43.9 %）。43.9 由 128.7 / 293 算出，论文表里写的是 44。
    - Callister、Rigaku、Zhou 2019（第二次升温）不进表，可在正文引用。
