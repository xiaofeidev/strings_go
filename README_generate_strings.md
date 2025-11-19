# Android 多语言字符串资源自动生成工具

## 📋 目录

- [功能介绍](#功能介绍)
- [环境搭建](#环境搭建)
- [依赖安装](#依赖安装)
- [快速开始](#快速开始)
- [使用方法](#使用方法)
  - [命令行方式](#命令行方式)
  - [Python函数调用](#python函数调用)
- [参数说明](#参数说明)
- [使用示例](#使用示例)
- [常见问题](#常见问题)

---

## 功能介绍

该工具可以从CSV或Excel文件自动生成Android应用的多语言字符串资源XML文件，支持：

- ✅ 读取CSV/Excel文件（支持`.csv`, `.xlsx`, `.xls`）
- ✅ 灵活的列识别机制（索引优先、列名模糊匹配、自动查找）
- ✅ 可配置的语言到`values`文件夹映射
- ✅ 支持注释插入
- ✅ 支持覆盖/追加两种模式
- ✅ 特殊字符自动转义（保留HTML标签）
- ✅ 命令行和Python函数两种调用方式

---

## 环境搭建

### 1. Python 版本要求

- **Python 3.7+** （推荐 Python 3.8 或更高版本）

### 2. 检查Python版本

打开命令行/终端，执行：

```bash
python --version
# 或
python3 --version
```

如果显示 `Python 3.x.x`，说明已安装Python。

### 3. 安装Python（如果未安装）

#### Windows
1. 访问 [Python官网](https://www.python.org/downloads/)
2. 下载最新的Python 3安装包
3. 运行安装程序，**务必勾选 "Add Python to PATH"**
4. 验证安装：`python --version`

#### macOS
```bash
# 使用 Homebrew 安装
brew install python3
```

#### Linux
```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip

# CentOS/RHEL
sudo yum install python3 python3-pip
```

---

## 依赖安装

### 方法1：使用 requirements.txt（推荐）

首先创建 `requirements.txt` 文件，内容如下：

```txt
pandas>=1.3.0
openpyxl>=3.0.0
xlrd>=2.0.0
```

然后在脚本所在目录执行：

```bash
cd C:\AndroidProject\jdo_projection_app\app\src\jdo\res
pip install -r requirements.txt
```

### 方法2：手动安装

```bash
# 安装 pandas（用于读取CSV/Excel）
pip install pandas

# 安装 openpyxl（用于读取.xlsx文件）
pip install openpyxl

# 安装 xlrd（用于读取.xls文件，可选）
pip install xlrd
```

### 验证安装

```bash
python -c "import pandas; print(pandas.__version__)"
python -c "import openpyxl; print(openpyxl.__version__)"
```

如果没有报错并显示版本号，说明安装成功。

---

## 快速开始

### 1. 准备CSV文件

确保CSV文件格式如下：

| 序号 | 模块 | Text ID | 中文 | 德语 | 备注 |
|------|------|---------|------|------|------|
| 1 | 首页 | jdo_projection_home_phone | 手机投屏 | Smartphone Bildschirmspiegelung | |
| 2 | 设置 | jdo_projection_setting | 设置 | Einstellungen | 设置页 |

### 2. 运行脚本

```bash
cd C:\PythonProject\strings_go

python generate_android_strings.py \
  --input input/strings_just_cd.csv \
  --lang-indices '{"中文": 3, "德语": 4}' \
  --lang-mapping '{"中文": "zh-rCN", "德语": "zh-rDE"}' \
  --comment-col 1 \
  --output-dir ./res
```

### 3. 查看生成的文件

脚本会在当前目录生成：

```
├── values-zh-rCN/
│   └── strings.xml    # 中文资源文件
└── values-zh-rDE/
    └── strings.xml    # 德语资源文件
```

---

## 使用方法

### 命令行方式

#### 基本用法（自动查找ID列）

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-indices '{"中文": 3, "德语": 4}'
```

#### 完整参数

```bash
python generate_android_strings.py \
  --input input/strings_just_cd.csv \
  --id-col 2 \
  --lang-indices '{"中文": 3, "德语": 4}' \
  --lang-mapping '{"中文": "zh-rCN", "德语": "zh-rDE"}' \
  --output-dir ./res \
  --comment-col 1 \
  --overwrite-mode overwrite
```

#### 使用列名匹配

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-names '{"中文": "中", "德语": "德"}' \
  --comment-col 5
```

### Python函数调用

在你的Python代码中：

```python
from generate_android_strings import generate_android_strings

# 基本用法
generate_android_strings(
    input_file='input/strings_just_cd.csv',
    lang_col_indices={"中文": 3, "德语": 4},
    lang_folder_mapping={"中文": "zh-rCN", "德语": "zh-rDE"}
)

# 完整参数
generate_android_strings(
    input_file='input/strings_just_cd.csv',
    id_col=2,  # ID列索引
    lang_col_indices={"中文": 3, "德语": 4},  # 语言列索引
    lang_folder_mapping={"中文": "zh-rCN", "德语": "zh-rDE"},  # 文件夹映射
    comment_col=1,  # 注释列索引
    output_dir='./res',  # 输出目录
    overwrite_mode='overwrite'  # 覆盖模式
)
```

---

## 参数说明

### 必需参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `--input` / `-i` | `str` | 输入的CSV或Excel文件路径 |

### 可选参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--id-col` | `str/int` | `None` | ID列名或索引，为空则自动查找包含"id"的列 |
| `--lang-indices` | `JSON` | `None` | **语言列索引字典**（优先级高），例如：`'{"中文": 3, "德语": 4}'` |
| `--lang-names` | `JSON` | `None` | 语言列名模糊匹配字典，例如：`'{"中文": "中", "德语": "德"}'` |
| `--comment-col` | `str/int` | `None` | 注释列名或索引 |
| `--output-dir` / `-o` | `str` | CSV同目录 | 输出目录路径 |
| `--lang-mapping` | `JSON` | 自动推断 | 语言名到values文件夹后缀的映射，例如：`'{"中文": "zh-rCN", "德语": "de"}'` |
| `--overwrite-mode` | `str` | `overwrite` | 文件覆盖模式：`overwrite`（覆盖）或 `append`（追加） |

### 参数优先级

1. **ID列识别**：参数指定 > 自动查找（列名包含'id'）
2. **语言列识别**：`lang_col_indices`（索引字典）> `lang_col_names`（列名匹配）

---

## 使用示例

### 示例1：基本用法

**CSV文件** (`strings.csv`):

```csv
序号,模块,Text ID,中文,德语
1,首页,jdo_projection_home_phone,手机投屏,Smartphone Bildschirmspiegelung
2,设置,jdo_projection_setting,设置,Einstellungen
```

**命令**：

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-indices '{"中文": 3, "德语": 4}' \
  --lang-mapping '{"中文": "zh-rCN", "德语": "de"}'
```

**生成的文件**：

- `values-zh-rCN/strings.xml`
- `values-de/strings.xml`

---

### 示例2：使用列名模糊匹配

**CSV文件** (`strings.csv`):

```csv
序号,模块,资源ID,中文翻译,德语翻译
1,首页,jdo_projection_home_phone,手机投屏,Smartphone Bildschirmspiegelung
```

**命令**：

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-names '{"中文": "中文", "德语": "德语"}'
```

脚本会自动查找列名包含"中文"和"德语"的列。

---

### 示例3：添加注释

**CSV文件** (`strings.csv`):

```csv
序号,模块,Text ID,中文,德语
1,首页texttool,jdo_projection_home_phone,手机投屏,Smartphone Bildschirmspiegelung
2,,jdo_projection_setting,设置,Einstellungen
```

**命令**：

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-indices '{"中文": 3, "德语": 4}' \
  --comment-col 1  # 使用"模块"列作为注释
```

**生成的XML** (`values-zh-rCN/strings.xml`):

```xml
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- 首页texttool -->
    <string name="jdo_projection_home_phone">手机投屏</string>
    <string name="jdo_projection_setting">设置</string>
</resources>
```

---

### 示例4：指定输出目录

```bash
python generate_android_strings.py \
  --input /path/to/strings.csv \
  --lang-indices '{"中文": 3, "德语": 4}' \
  --output-dir ./app/src/main/res
```

生成的文件会在 `./app/src/main/res/values-xx/strings.xml`

---

### 示例5：Python函数调用

```python
from generate_android_strings import generate_android_strings

# 示例：从CSV生成多语言资源
generated_files = generate_android_strings(
    input_file='input/strings_just_cd.csv',
    id_col=2,  # 或使用列名 'text id'
    lang_col_indices={
        "中文": 3,
        "德语": 4,
        "英语": 5
    },
    lang_folder_mapping={
        "中文": "zh-rCN",
        "德语": "zh-rDE",
        "英语": "en"
    },
    comment_col=1,
    output_dir='./res',
    overwrite_mode='overwrite'
)

print(f"生成了 {len(generated_files)} 个文件:")
for file in generated_files:
    print(f"  - {file}")
```

---

## 常见问题

### Q1: 如何处理CSV文件编码问题？

**A**: 脚本会自动尝试以下编码顺序：
1. `utf-8-sig`（带BOM的UTF-8）
2. `gbk`（简体中文）
3. `latin1`

如果仍然出现乱码，请确保CSV文件保存为 **UTF-8 编码**。

在Excel中保存为UTF-8 CSV：
1. 文件 → 另存为
2. 选择 **CSV UTF-8（逗号分隔）** 格式

---

### Q2: 脚本报错 `ModuleNotFoundError: No module named 'pandas'`

**A**: 说明未安装依赖库，请执行：

```bash
pip install pandas openpyxl
```

---

### Q3: 如何自动查找ID列？

**A**: 不指定 `--id-col` 参数，脚本会自动查找列名包含 `'id'` 的列（不区分大小写）。

```bash
python generate_android_strings.py --input strings.csv --lang-indices '{"中文": 3}'
```

---

### Q4: 如何处理特殊字符（引号、HTML标签等）？

**A**: 脚本会自动处理：

- **引号** `"`：转义为 `\"`
- **单引号** `'`：转义为 `\'`
- **&** 符号：转义为 `&amp;`
- **HTML标签**：保留（如 `<font color="#FF0000">文本</font>`）

示例CSV：
```csv
资源ID,中文
jdo_projection_text,"这是\"引号\"测试"
jdo_projection_html,"<font color='#FF0000'>红色文本</font>"
```

生成的XML：
```xml
<string name="jdo_projection_text">这是\"引号\"测试</string>
<string name="jdo_projection_html"><font color='#FF0000'>红色文本</font></string>
```

---

### Q5: 如何同时使用索引和列名匹配？

**A**: 索引优先级更高。对于某些语言使用索引，其他语言使用列名匹配：

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-indices '{"中文": 3}' \
  --lang-names '{"德语": "德", "英语": "英"}'
```

脚本会：
- 使用索引 3 查找中文列
- 自动查找列名包含"德"和"英"的列

---

### Q6: 如何批量处理多个CSV文件？

**A**: 可以使用Python脚本循环调用：

```python
from generate_android_strings import generate_android_strings
from pathlib import Path

csv_files = Path('.').glob('*.csv')

for csv_file in csv_files:
    print(f"\n处理文件: {csv_file}")
    generate_android_strings(
        input_file=str(csv_file),
        lang_col_indices={"中文": 3, "德语": 4},
        lang_folder_mapping={"中文": "zh-rCN", "德语": "de"}
    )
```

或使用Shell脚本（Linux/macOS）：

```bash
#!/bin/bash
for file in *.csv; do
    echo "处理文件: $file"
    python generate_android_strings.py \
      --input "$file" \
      --lang-indices '{"中文": 3, "德语": 4}'
done
```

---

### Q7: 追加模式（append）如何使用？

**A**: 追加模式会保留现有XML文件中的字符串，只更新CSV中存在的条目：

```bash
python generate_android_strings.py \
  --input new_strings.csv \
  --lang-indices '{"中文": 3}' \
  --overwrite-mode append
```

⚠️ **注意**：当前版本追加模式暂未实现，将默认使用覆盖模式。

---

### Q8: 如何自定义语言文件夹后缀？

**A**: 使用 `--lang-mapping` 参数：

```bash
python generate_android_strings.py \
  --input strings.csv \
  --lang-indices '{"中文简体": 3, "中文繁体": 4}' \
  --lang-mapping '{"中文简体": "zh-rCN", "中文繁体": "zh-rTW"}'
```

---

### Q9: 生成的XML格式不正确怎么办？

**A**: 检查以下几点：

1. **CSV格式**：确保CSV格式正确，字段用逗号分隔
2. **空值处理**：脚本会自动跳过空的字符串ID和空的翻译内容
3. **特殊字符**：确保特殊字符正确转义

如果问题仍然存在，请提供：
- CSV文件样例
- 错误信息
- 生成的XML片段

---

### Q10: 如何在Windows PowerShell中使用？

**A**: PowerShell中JSON参数需要转义：

```powershell
python generate_android_strings.py `
  --input strings.csv `
  --lang-indices '{\"中文\": 3, \"德语\": 4}' `
  --lang-mapping '{\"中文\": \"zh-rCN\", \"德语\": \"de\"}'
```

或者使用单引号（推荐）：

```powershell
python generate_android_strings.py --input strings.csv --lang-indices '{"中文": 3, "德语": 4}'
```

---

## 联系与反馈

如有问题或建议，请联系开发团队或提交Issue。

---

**最后更新**: 2025-11-17
**版本**: v1.0.0
