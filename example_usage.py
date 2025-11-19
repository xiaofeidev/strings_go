#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android 多语言字符串资源生成工具 - 使用示例

本文件展示了如何使用 generate_android_strings 模块生成Android字符串资源。
"""

from generate_android_strings import generate_android_strings
from pathlib import Path


def example_1_basic_usage():
    """示例1：基本用法 - 使用列索引"""
    print("\n" + "=" * 60)
    print("示例1：基本用法 - 使用列索引")
    print("=" * 60)

    generate_android_strings(
        input_file='input/strings_just_cd.csv',
        lang_col_indices={
            "中文": 3,  # 第4列（索引从0开始）
            "德语": 4   # 第5列
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE"
        }
    )


def example_2_with_comment():
    """示例2：带注释"""
    print("\n" + "=" * 60)
    print("示例2：带注释")
    print("=" * 60)

    generate_android_strings(
        input_file='input/strings_just_cd.csv',
        lang_col_indices={
            "中文": 3,
            "德语": 4
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE"
        },
        comment_col=1  # 使用"模块"列作为注释
    )


def example_3_custom_output():
    """示例3：指定输出目录"""
    print("\n" + "=" * 60)
    print("示例3：指定输出目录")
    print("=" * 60)

    # 创建测试输出目录
    output_dir = Path('./test_output')

    generate_android_strings(
        input_file='input/strings_just_cd.csv',
        lang_col_indices={
            "中文": 3,
            "德语": 4
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE"
        },
        output_dir=str(output_dir)
    )

    print(f"\n文件已生成到: {output_dir.absolute()}")


def example_4_column_name_matching():
    """示例4：使用列名模糊匹配"""
    print("\n" + "=" * 60)
    print("示例4：使用列名模糊匹配")
    print("=" * 60)

    generate_android_strings(
        input_file='input/strings_just_cd.csv',
        lang_col_names={
            "中文": "中",  # 匹配列名包含"中"的列
            "德语": "德"   # 匹配列名包含"德"的列
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE"
        }
    )


def example_5_auto_id_column():
    """示例5：自动查找ID列"""
    print("\n" + "=" * 60)
    print("示例5：自动查找ID列")
    print("=" * 60)

    # 不指定 id_col 参数，脚本会自动查找列名包含'id'的列
    generate_android_strings(
        input_file='input/strings_just_cd.csv',
        # id_col 参数省略，自动查找
        lang_col_indices={
            "中文": 3,
            "德语": 4
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE"
        }
    )


def example_6_multiple_languages():
    """示例6：多语言生成"""
    print("\n" + "=" * 60)
    print("示例6：多语言生成")
    print("=" * 60)

    generate_android_strings(
        input_file='input/strings_just_cd.csv',
        lang_col_indices={
            "中文": 3,
            "德语": 4,
            # 如果有更多语言列，可以继续添加
            # "英语": 5,
            # "法语": 6,
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE",
            # "英语": "en",
            # "法语": "fr",
        },
        comment_col=1
    )


def example_7_get_generated_files():
    """示例7：获取生成的文件列表"""
    print("\n" + "=" * 60)
    print("示例7：获取生成的文件列表")
    print("=" * 60)

    generated_files = generate_android_strings(
        input_file='input/strings_just_cd.csv',
        lang_col_indices={
            "中文": 3,
            "德语": 4
        },
        lang_folder_mapping={
            "中文": "zh-rCN",
            "德语": "zh-rDE"
        }
    )

    print("\n生成的文件:")
    for i, file_path in enumerate(generated_files, 1):
        print(f"  {i}. {file_path}")
        # 读取并显示前5行
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()[:5]
            print("     内容预览:")
            for line in lines:
                print(f"     {line.rstrip()}")


def main():
    """主函数 - 运行所有示例"""
    print("\n")
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 8 + "Android 多语言字符串资源生成工具 - 示例脚本" + " " * 8 + "║")
    print("╚" + "═" * 58 + "╝")

    # 检查输入文件是否存在
    input_file = Path('input/strings_just_cd.csv')
    if not input_file.exists():
        print(f"\n⚠ 警告: 未找到输入文件 '{input_file}'")
        print("请确保CSV文件位于当前目录下，或修改示例中的文件路径。\n")
        return

    # 运行示例（选择你想运行的示例）
    try:
        # 示例1：基本用法
        # example_1_basic_usage()

        # 取消注释以运行其他示例：

        example_2_with_comment()
        # example_3_custom_output()
        # example_4_column_name_matching()
        # example_5_auto_id_column()
        # example_6_multiple_languages()
        # example_7_get_generated_files()

    except Exception as e:
        print(f"\n✗ 运行示例时出错: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
