# 提交指南（中文，只给你自己看）

整套作业已经做完并跑通了。下面是你还需要亲手做的 4 件事，大约 30 分钟。

---

## 一、先花 20 分钟看懂它（必须）

作业要你**本人现场讲 60 分钟**，评分里 "Live delivery" 占 8/20。所以请至少：

1. 打开 `lecture.ipynb`，从头到尾 Run all 一遍（约 70 秒），把每个输出看一遍。
2. 读一遍 `SPEAKER_NOTES.md`（逐段讲稿 + 预设问答），这是照着你现场用的稿子。
3. 记住三个数：**Ωm = 0.327 ± 0.019，χ²/dof = 0.884，M = −19.36**。
4. 记住一句话的物理主线：**超新星测的是 m(z) 的形状，形状里的参数是 Ωm；M 和 H₀ 一起藏在零点里，所以这个拟合不报 H₀。**

主题是"用 1371 颗 Ia 型超新星测宇宙物质密度"，走的是作业里的 Route B（真实实验数据处理），数据是公开的 Pantheon+ 数据集（1701 条光变曲线）。

---

## 二、推到 GitHub（10 分钟）

1. 在 GitHub 新建仓库，名字建议 `pantheon-omega-m-lecture`，**Public**（Colab 徽章要能访问）。
2. 在本文件夹里执行：

```bash
cd pantheon-omega-m-lecture
git init
git add .
git commit -m "One-hour notebook lecture: Omega_m from Pantheon+ supernovae"
git branch -M main
git remote add origin https://github.com/<你的用户名>/pantheon-omega-m-lecture.git
git push -u origin main
```

> `cache/` 已被 `.gitignore` 排除（33 MB 协方差矩阵在运行时自动下载并校验 SHA-256），仓库只有约 3 MB。

3. **替换两处占位符**（就两处，`YOUR-GITHUB-USER`）：

| 文件 | 位置 | 改成 |
|---|---|---|
| `README.md` | 第 3 行徽章链接 | 你的仓库地址 |
| `lecture.ipynb` | 第 3 个代码单元的 `REPO_URL` | `https://github.com/<你的用户名>/pantheon-omega-m-lecture.git` |

改完重新提交一次。`REPO_URL` 只在一个情况下会用到：别人把 `lecture.ipynb` 单独丢进空白 Colab（没有 src/ 和 data/）时，它会自动 clone 仓库。

4. 装依赖、跑测试（可选，但建议做一次留个记录）：

```bash
pip install -r requirements.txt
pytest -q        # 应该是 25 passed
```

---

## 三、生成 Colab 链接（2 分钟）

打开 <https://colab.research.google.com/github/你的用户名/pantheon-omega-m-lecture/blob/main/lecture.ipynb>，
确认 *Runtime → Run all* 能跑完（约 70 秒，首次会下载 33 MB 协方差矩阵），然后把这个链接发给老师/班级群。
上课时第一页就有这个链接，同学点开 → *File → Save a copy in Drive* 就能跟着跑。

---

## 四、提交清单（对照作业 PDF 逐条）

| 作业要求 | 文件 | 状态 |
|---|---|---|
| lecture.ipynb（输出已清空，Run all 可跑） | `lecture.ipynb` | ✅ |
| lecture_executed.html（含全部输出） | `lecture_executed.html` | ✅ |
| GitHub 仓库（notebook、src/、tests/、requirements、README、LICENSE、data） | 整个文件夹 | ✅ |
| 现场 60 分钟（45 讲 + 10 练习 + 5 问答） | `SPEAKER_NOTES.md` | 待你讲 |
| REFLECTION.md 一页 | `REFLECTION.md` | ✅ |
| 三个难度练习 + 隐藏答案 | §7 折叠块 + `solutions.ipynb` | ✅ |
| ≥3 个自动检查 + pytest | notebook 里 7 个 assert / `tests/` 25 个 | ✅ |
| 依赖固定、种子固定、无绝对路径、运行 <10 min | 见 README 检查表 | ✅ |
| AI 使用声明 | `README.md` 最后一节 | ✅（已如实声明） |

---

## 五、两个要提醒你的事

1. **主题审批**：作业前提是"已批准/修改后批准的开题"。我按你的等离体物理背景之外选了一个通用且容易讲透的题目（超新星测 Ωm）。如果老师批的题目不是这个，把开题提交记录发我，我按原题重做——数据管线、验证、练习都能复用。
2. **AI 使用声明**：`README.md` 里已经如实写了用了豆包辅助（哪些部分、哪些环节）。作业明确要求声明，隐瞒按学术诚信处理，所以别删这一节。同时请你自己核对一遍文中每个论断和引用——最后的责任是你的。

---

## 文件说明

* `lecture.ipynb` — 上课用的课件本体（61 个单元，含 12 张图）
* `lecture_executed.html` — 断网/崩溃时的备份，也是给不装 Python 的评审看的版本
* `solutions.ipynb` — 三道练习的完整答案（可直接运行）
* `SPEAKER_NOTES.md` — 逐段讲稿、时间点、预设问答（现场用）
* `REFLECTION.md` — 一页反思（已按"复现了什么/没复现什么/会怎么改"写）
* `src/` — 数据下载与校验、宇宙学距离、拟合与误差、绘图风格
* `tests/` — 25 个 pytest 测试，和 notebook 里的 assert 一一对应
* `data/` — 原始数据表（未修改，带 SHA-256）+ 文献参考值（带出处）
* `figures/` — README 里用的两张图
