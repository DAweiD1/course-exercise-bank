---
course: FIN 101
course_zh: 示例课程
lecture: 2
title: 现值、自助法与久期
title_en: Present Value, Bootstrapping and Duration
doc_tag: 例题集
date: 2026-12-03
source_note: 依据示例课件整理（本文件全部为自拟题，不是任何真实课程的题目）
---

:::card 例 2-1 · 国库券报价反解折现因子与两种利率

课件 2.2 Treasury Bills and Compounding　·　公式表 L02 §折现因子 / §利率与复利频率

**原题**

A 182-day Treasury bill with face value \$100 is quoted at \$97.477.
(a) What is its discount factor $Z(t,T)$?
(b) What semi-annually compounded annualised rate $r_{2}(t,T)$ does this price imply?
(c) What continuously compounded rate $r(t,T)$ does it imply?

**题意**

已知零息国库券的价格，先换成折现因子，再把同一个折现因子换算成半年复利与连续复利两种年化口径。
三问是同一个信息（97.477 的价格）的三种写法，不是三个独立结论。

**解析**

(a) 零息债券的价格除以面值就是折现因子：

$$ Z(t,T)=\frac{97.477}{100}=0.97477 $$

(b) 半年复利下一个半年正好一期，所以 $2(T-t)=1$。由 $Z=\left(1+r_{2}/2\right)^{-2(T-t)}$ 反解：

$$ r_{2}=2\left(Z^{-1}-1\right)=2\times\left(\frac{1}{0.97477}-1\right)=2\times0.025883=5.18\% $$

先取倒数（得到累积增长因子 $1.025883$），再减 1 得期间收益率，最后乘 2 年化。
最容易错的是直接把 $0.97477$ 减 1，那是把「价格」当成了「收益率」。

(c) 连续复利是取对数再年化，时间长度 182/365 年：

$$ r=-\frac{\ln Z}{T-t}=-\frac{\ln 0.97477}{0.5}=\frac{0.025548}{0.5}=5.11\% $$

**公式**

$$ Z(t,T)=\left[1+\frac{r_{n}(t,T)}{n}\right]^{-n(T-t)},\qquad r(t,T)=-\frac{\ln Z(t,T)}{T-t} $$

$n$ 一年复利次数（$n=1$ 按年、$2$ 半年、$\infty$ 连续）；$r_{n}$ 是年化**报价**利率，不是每期利率；
$T-t$ 以年为单位，182 天要写 $182/365$ 而不是 $182$。

**答案**

$Z=0.97477$；$r_{2}=5.18\%$（半年复利年化）；$r=5.11\%$（连续复利年化）。
连续复利利率最低，因为它是复利频率趋向无穷的极限。

:::

:::card 例 2-2 · 用两只债券自助法解出两个折现因子

课件 2.4 Bootstrapping　·　公式表 L02 §附息债券

**原题**

A 6-month zero-coupon bond with face value \$100 trades at \$98.50. A 1-year bond with a 4% coupon
(payable semi-annually) and face value \$100 trades at \$99.00.
Compute the discount factors $Z(t,T_{1})$ and $Z(t,T_{2})$, and the 1-year semi-annually
compounded rate $r_{2}(t,T_{2})$.

**题意**

短端折现因子由零息债券直接给出；长端折现因子要用附息债券的价格，把已解出的短端折现因子扣掉，
剩下的才是本金那一期的折现因子。这就是自助法（bootstrapping）。

**解析**

第一步，6 个月零息债券直接给出短端：

$$ Z(t,T_{1})=\frac{98.50}{100}=0.9850 $$

第二步，1 年债券每期票息 $=100\times 4\%/2=2$，剩下两个现金流：6 个月的 2 和 12 个月的 102。
价格等于两笔现金流的现值之和：

$$ 99.00=2\times Z(t,T_{1})+102\times Z(t,T_{2}) $$

把 $Z(t,T_{1})=0.9850$ 代进去，只剩一个未知数：

$$ Z(t,T_{2})=\frac{99.00-2\times0.9850}{102}=\frac{99.00-1.97}{102}=\frac{97.03}{102}=0.951274 $$

第三步，把长端折现因子换算成 1 年期半年复利利率（$2(T-t)=2$ 期）：

$$ r_{2}(t,T_{2})=2\left(Z^{-1/2}-1\right)=2\times\left(\frac{1}{\sqrt{0.951274}}-1\right)=2\times0.025291=5.06\% $$

注意分母是 $1+\frac{c}{2}$ 的等价形式：这里把 102（本金加末期票息）单独拎出来，所以是除以 102 而不是 100。

**公式**

$$ P_{c}(t,T_{n})=\frac{c}{2}\times100\times\sum_{i=1}^{n}Z(t,T_{i})+100\times Z(t,T_{n}) $$

$$ Z(t,T_{i})=\frac{P_{c}(t,T_{i})-\frac{c_{i}}{2}\times100\times\sum_{j=1}^{i-1}Z(t,T_{j})}{100\left(1+\frac{c_{i}}{2}\right)} $$

$c$ 年化票息率（$4\%$ 时每期票息 $\frac{4\%}{2}\times100=2$）；$n$ 剩余付息次数；
$Z(t,T_{i})$ 必须按期限分别取，不能用一个平均利率代替。

**答案**

$Z(t,T_{1})=0.9850$，$Z(t,T_{2})=0.951274$，$r_{2}(t,T_{2})=5.06\%$（半年复利年化）。
折现因子随期限递减（$0.9850>0.951274$），与正利率一致。

:::

:::card 例 2-3 · 用久期估计利率上行 10 个基点的价格变化

课件 3.1 Duration　·　公式表 L03 §久期与凸性

**原题**

A 3-year bond pays a 5% annual coupon and has face value \$100. Its yield to maturity is 5%.
(a) Compute its Macaulay duration.
(b) Use duration to estimate the percentage price change for a 10 basis point rise in yield.
(c) Reprice the bond at the new yield and explain the difference from the estimate.

**题意**

(a) 是久期的定义式直接算；(b) 用一阶近似把「利率变动」换算成「价格变动」；
(c) 重新定价看一阶近似的误差来自哪里——凸性。

**解析**

(a) 先算每一期现金流的现值。YTM 5% 时价格恰为面值 100：

$$ P=\frac{5}{1.05}+\frac{5}{1.05^{2}}+\frac{105}{1.05^{3}}=4.7619+4.5351+90.7026=100.00 $$

久期是「现值加权的到期时间」，权重是每笔现金流现值占价格的比例：

$$ D=\sum_{i=1}^{3}t_{i}\times\frac{CF_{i}/(1+y)^{t_{i}}}{P}=\frac{1\times4.7619+2\times4.5351+3\times90.7026}{100}=\frac{285.94}{100}=2.8594 $$

注意最后一笔权重大（90.7%），所以久期被拉向 3 年那一期。

(b) 利率上行 10 个基点即 $\mathrm{d}y=+0.001$，用一阶近似：

$$ \frac{\mathrm{d}P}{P}\approx-D\times\mathrm{d}y=-2.8594\times0.001=-0.2859\% $$

价格约从 100 跌到 $100\times(1-0.002859)=99.714$。

(c) 按 5.1% 重新贴现：

$$ P'=\frac{5}{1.051}+\frac{5}{1.051^{2}}+\frac{105}{1.051^{3}}=4.7574+4.5265+90.4225=99.7064 $$

真实跌幅 $-0.2936\%$，比久期估计的 $-0.2859\%$ 多跌了约 $0.008$ 个百分点。
差额来自二阶项（凸性）：利率上行时债券价格是凸的，久期高估了价格、低估了跌幅；
变动越大、凸性越大，这个差越明显。

**公式**

$$ D=\sum_{i=1}^{n}t_{i}w_{i},\qquad w_{i}=\frac{CF_{i}/(1+y)^{t_{i}}}{P},\qquad \frac{\mathrm{d}P}{P}\approx-D\,\mathrm{d}y+\frac{1}{2}C\left(\mathrm{d}y\right)^{2} $$

$t_{i}$ 第 $i$ 笔现金流的时间（年）；$w_{i}$ 该笔现金流现值占价格的权重，$\sum w_{i}=1$；
$y$ 到期收益率（与 $t$ 同一复利口径）；$D$ 单位为年，$\mathrm{d}y$ 用小数（10 bp $=0.001$）。

**答案**

(a) $D=2.8594$ 年。(b) 约 $-0.286\%$，价格约 $99.714$。(c) 真实价格 $99.7064$，
跌幅 $-0.294\%$；差 $0.008$ 个百分点来自凸性二阶项。

:::

:::pagebreak
## !索引

| 题号 | 课件页 | 小节 | 主题 | 考查点 | 公式表 |
| --- | --- | --- | --- | --- | --- |
| 例 2-1 | p13 | 2.2 | 国库券报价 | 折现因子 ↔ 三种利率口径互转 | L02 §折现因子 |
| 例 2-2 | p30 | 2.4 | 自助法 | 由附息债券价格反解长端折现因子 | L02 §附息债券 |
| 例 2-3 | p37 | 3.1 | 久期 | 久期定义 + 一阶近似 + 凸性修正 | L03 §久期与凸性 |