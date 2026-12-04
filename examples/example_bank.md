---
course: FIN 101
course_zh: 示例课程
lecture: 2
title: 现值、自助法与久期
title_en: Present Value, Bootstrapping and Duration
doc_tag: 例题集
date: 2026-12-04
source_note: 依据示例课件整理（全部为自拟题，不是任何真实课程的题目）；公式编号 (2.x)、(3.x) 为演示用，实际按你的公式表编号
---

:::card 例 2-1 · 国库券报价反解折现因子与两种利率

课件 2.2 Treasury Bills and Compounding · 公式表 (2.1)、(2.3)、(2.5)

**原题**

A 180-day Treasury bill with face value \$100 is quoted at \$97.477.
(a) What is its discount factor $Z(t,T)$?
(b) What semi-annually compounded annualised rate $r_{2}(t,T)$ does this price imply?
(c) What continuously compounded rate $r(t,T)$ does it imply?

**译文**

一张 180 天到期、面值 100 美元的国库券报价为 97.477 美元。
(a) 它的折现因子 $Z(t,T)$ 是多少？
(b) 这个价格隐含的半年复利年化利率 $r_{2}(t,T)$ 是多少？
(c) 它隐含的连续复利利率 $r(t,T)$ 又是多少？

**解析**

**(a) 套 (2.1)｜折现因子**：零息债券的价格除以面值，回答「将来拿 1 块，今天要花多少」：

$$ Z(t,T)=\frac{P_{z}(t,T)}{100}=\frac{97.477}{100}=0.97477 $$

**(b) 套 (2.3) 右式｜由折现因子反解报价利率**：180 天 = 0.5 年，半年复利 $n=2$，所以 $n(T-t)=1$：

$$ r_{n}(t,T)=n\left[Z(t,T)^{-\frac{1}{n(T-t)}}-1\right]=2\left[0.97477^{-1}-1\right]=2\times0.025883=5.18\% $$

先取倒数得到累积增长因子 $1.025883$，再减 1、乘 2 年化。

**(c) 套 (2.5)｜连续复利**：$T-t=0.5$ 年，取对数再年化：

$$ r(t,T)=-\frac{\ln Z(t,T)}{T-t}=-\frac{\ln0.97477}{0.5}=\frac{0.025548}{0.5}=5.11\% $$

**答案**

$Z=0.97477$；$r_{2}=5.18\%$（半年复利年化）；$r=5.11\%$（连续复利年化）。
连续复利最低，因为它是复利频率趋向无穷的极限。

:::

:::card 例 2-2 · 用两只债券自助法解出两个折现因子

课件 2.4 Bootstrapping · 公式表 (2.8)、(2.9)、(2.10)、(2.3)

**原题**

A 6-month zero-coupon bond with face value \$100 trades at \$98.50. A 1-year bond with a 4% coupon
(payable semi-annually) and face value \$100 trades at \$99.00.
Compute the discount factors $Z(t,T_{1})$ and $Z(t,T_{2})$, and the 1-year semi-annually
compounded rate $r_{2}(t,T_{2})$.

**译文**

一只面值 100 美元、6 个月到期的零息债券成交价为 98.50 美元。另有一只面值 100 美元、
票息率 4%（每半年付息一次）、1 年期的债券，成交价为 99.00 美元。
求折现因子 $Z(t,T_{1})$ 与 $Z(t,T_{2})$，以及 1 年期半年复利年化利率 $r_{2}(t,T_{2})$。

**解析**

**(1) 套 (2.8)｜零息债券价格**：6 个月的折扣直接由价格除面值得出：

$$ P_{z}(t,T_{1})=100\times Z(t,T_{1})=98.50\ \Longrightarrow\ Z(t,T_{1})=0.9850 $$

**(2) 套 (2.9)｜附息债券定价**：每期票息 $=100\times4\%/2=2$，末期 $100+2=102$：

$$ P_{c}(t,T_{n})=\frac{c}{2}\times100\times\sum_{i=1}^{n}Z(t,T_{i})+100\times Z(t,T_{n})=2\times Z(t,T_{1})+102\times Z(t,T_{2})=99.00 $$

**(3) 套 (2.10) 右式｜自助法递推**：把 $Z(t,T_{1})=0.9850$ 代进去，只剩 $Z(t,T_{2})$ 一个未知数：

$$ Z(t,T_{i})=\frac{P_{c}(t,T_{i})-\frac{c_{i}}{2}\times100\times\sum_{j=1}^{i-1}Z(t,T_{j})}{100\left(1+\frac{c_{i}}{2}\right)} $$

$$ Z(t,T_{2})=\frac{99.00-2\times0.9850}{102}=\frac{99.00-1.97}{102}=\frac{97.03}{102}=0.951274 $$

**(4) 套 (2.3) 右式｜换成半年复利年化**：1 年期、半年复利，$n(T-t)=2$：

$$ r_{2}(t,T_{2})=n\left[Z(t,T_{2})^{-\frac{1}{n(T-t)}}-1\right]=2\left[0.951274^{-\frac{1}{2}}-1\right]=2\times0.025291=5.06\% $$

**答案**

$Z(t,T_{1})=0.9850$，$Z(t,T_{2})=0.951274$，$r_{2}(t,T_{2})=5.06\%$（半年复利年化）。
折现因子随期限递减（$0.9850>0.951274$），与正利率一致。

:::

:::card 例 2-3 · 用久期估计利率上行 10 个基点的价格变化

课件 3.1 Duration · 公式表 (3.1)、(3.2)

**原题**

A 3-year bond pays a 5% annual coupon and has face value \$100. Its yield to maturity is 5%.
(a) Compute its Macaulay duration.
(b) Use duration to estimate the percentage price change for a 10 basis point rise in yield.
(c) Reprice the bond at the new yield and explain the difference from the estimate.

**译文**

一只 3 年期债券每年付息一次、票息率 5%、面值 100 美元，其到期收益率为 5%。
(a) 求它的麦考利久期。
(b) 用久期估计收益率上行 10 个基点时的价格变动百分比。
(c) 按新的收益率重新给债券定价，并解释与估计值之间差异的来源。

**解析**

**(a) 套 (3.1)｜麦考利久期**：先算各期现值，权重是每笔现值占价格的比例：

$$ D=\sum_{i=1}^{n}t_{i}\,\frac{CF_{i}/(1+y)^{t_{i}}}{P}=\frac{1\times4.7619+2\times4.5351+3\times90.7029}{100}=\frac{285.94}{100}=2.8594 $$

最后一期现值 90.70、权重 90.7%，所以久期被拉向 3 年那一期。

**(b) 套 (3.2)｜久期的一阶近似**：10 个基点即 $\mathrm{d}y=0.001$：

$$ \frac{\mathrm{d}P}{P}\approx-D\,\mathrm{d}y=-2.8594\times0.001=-0.2859\% $$

价格约从 100 跌到 $100\times(1-0.002859)=99.714$。

**(c) 重新定价**：按 5.1% 重新贴现同一张债券：

$$ P'=\frac{5}{1.051}+\frac{5}{1.051^{2}}+\frac{105}{1.051^{3}}=4.7574+4.5263+90.4443=99.7282 $$

真实跌幅 $-0.2718\%$，久期估的是 $-0.2859\%$——**久期把跌幅估大了**。差额来自二阶凸性项：
利率上行时价格曲线是凸的，实际价格高于久期那条直线，所以真跌得少一点。

**答案**

(a) $D=2.8594$ 年。(b) 约 $-0.286\%$，价格约 $99.714$。(c) 真实价格 $99.7282$，
真实跌幅 $-0.272\%$；与久期估计差 $0.014$ 个百分点，来自凸性二阶项。

:::
