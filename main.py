#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目入口脚本（非命令行参数形式）

通过预定义的配置变量调用 `generate_android_strings`，
方便在 IDE 中直接运行，或被其他模块导入复用。
"""

from pathlib import Path

from generate_android_strings import generate_android_strings


# =========================
# 配置区域：可根据需要修改
# =========================

# 输入文件（位于 input 目录下）
INPUT_DIR: Path = Path("input")
# INPUT_FILE_NAME: str = "strings_just_cd.csv"
INPUT_FILE_NAME: str = "1024.xlsx"
INPUT_FILE: Path = INPUT_DIR / INPUT_FILE_NAME

# 输出目录（所有 values-xx 将生成在此目录下，例如 res/values-zh-rCN/strings.xml）
OUTPUT_DIR: Path = Path("res_new")

# ID 列（可为索引或列名，这里使用索引示例，可按需要修改）
ID_COL = 2  # 或者使用列名，例如：ID_COL = "text id"

# 语言列索引配置（索引从 0 开始）
# 注意：对于当前 CSV 中尚未存在的语言列，可以先配置为“超出当前列范围”的索引；
# 代码会自动跳过这些无效索引，仅处理实际存在的语言列。
LANG_COL_INDICES = {
    "中文": 3,
    "日语": 4,  # 当前输入文件中不存在的列索引，占位用
    "德语": 5,
    "英语": 6,  # 当前输入文件中不存在的列索引，占位用

}

# 语言到 values 文件夹后缀的映射
LANG_FOLDER_MAPPING = {
    "中文": "zh-rCN",
    "德语": "zh-rDE",
    "英语": "en",
    "日语": "ja",
}

# 注释列（可为索引或列名；为 None 时不生成注释）
COMMENT_COL = 1  # 使用“模块”列作为注释；如不需要注释可设为 None

# 覆盖模式，建议不动
OVERWRITE_MODE = "overwrite"  # 目前仅支持 overwrite，append 会退化为 overwrite


def run_generate() -> None:
    """
    执行字符串资源生成的主函数。

    可在其他模块中导入并调用：

        from main import run_generate
        run_generate()
    """
    print("\n" + "=" * 60)
    print("非命令行入口：根据配置生成 Android 多语言字符串资源")
    print("=" * 60)

    # 基本存在性检查，给出更友好的提示
    if not INPUT_FILE.exists():
        print(f"✗ 未找到输入文件: {INPUT_FILE}")
        print("  请确认 CSV 文件是否已放在 input 目录下，文件名是否正确。")
        return

    # 调用核心生成函数
    generated_files = generate_android_strings(
        input_file=str(INPUT_FILE),
        id_col=ID_COL,
        lang_col_indices=LANG_COL_INDICES,
        lang_col_names=None,
        comment_col=COMMENT_COL,
        output_dir=str(OUTPUT_DIR),
        lang_folder_mapping=LANG_FOLDER_MAPPING,
        overwrite_mode=OVERWRITE_MODE,
    )

    print("\n生成完成，文件列表：")
    for i, f in enumerate(generated_files, 1):
        print(f"  {i}. {f}")


if __name__ == "__main__":
    run_generate()


