#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Android 多语言字符串资源自动生成工具

从CSV/Excel文件自动生成Android应用的多语言字符串资源XML文件。

用法:
    命令行:
        python generate_android_strings.py --input file.csv --lang-indices '{"中文": 3, "德语": 4}'

    Python函数:
        from generate_android_strings import generate_android_strings
        generate_android_strings('file.csv', lang_col_indices={"中文": 3, "德语": 4})
"""

import pandas as pd
import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Optional, Union, List, Tuple
import xml.etree.ElementTree as ET
from xml.dom import minidom


class AndroidStringsGenerator:
    """Android字符串资源生成器"""

    def __init__(self, input_file: str):
        """
        初始化生成器

        Args:
            input_file: CSV或Excel文件路径
        """
        self.input_file = Path(input_file)
        if not self.input_file.exists():
            raise FileNotFoundError(f"输入文件不存在: {input_file}")

        self.df = None
        self.id_col_idx = None
        self.lang_cols = {}  # {语言名: 列索引}
        self.comment_col_idx = None

    def load_data(self) -> pd.DataFrame:
        """
        加载CSV或Excel数据

        Returns:
            DataFrame对象
        """
        file_ext = self.input_file.suffix.lower()

        try:
            if file_ext == '.csv':
                # 读取CSV，尝试不同编码
                try:
                    self.df = pd.read_csv(self.input_file, encoding='utf-8-sig')
                except UnicodeDecodeError:
                    try:
                        self.df = pd.read_csv(self.input_file, encoding='gbk')
                    except:
                        self.df = pd.read_csv(self.input_file, encoding='latin1')
            elif file_ext in ['.xlsx', '.xls']:
                self.df = pd.read_excel(self.input_file)
            else:
                raise ValueError(f"不支持的文件格式: {file_ext}，仅支持.csv, .xlsx, .xls")

            # 将所有列名转为小写
            self.df.columns = [str(col).lower().strip() for col in self.df.columns]

            print(f"✓ 成功加载文件: {self.input_file}")
            print(f"  行数: {len(self.df)}, 列数: {len(self.df.columns)}")
            print(f"  列名: {list(self.df.columns)}")

            return self.df

        except Exception as e:
            raise Exception(f"加载文件失败: {str(e)}")

    def identify_id_column(self, id_col: Optional[Union[str, int]] = None) -> int:
        """
        识别ID列

        Args:
            id_col: 指定的ID列名或索引，为空则自动查找

        Returns:
            ID列的索引
        """
        if id_col is not None:
            # 参数指定了ID列
            if isinstance(id_col, int):
                if id_col >= len(self.df.columns):
                    raise ValueError(f"ID列索引 {id_col} 超出范围（共{len(self.df.columns)}列）")
                self.id_col_idx = id_col
            else:
                # 列名
                id_col_lower = str(id_col).lower().strip()
                if id_col_lower not in self.df.columns:
                    raise ValueError(f"找不到ID列: {id_col}")
                self.id_col_idx = self.df.columns.get_loc(id_col_lower)
        else:
            # 自动查找包含'id'的列
            id_cols = [i for i, col in enumerate(self.df.columns) if 'id' in col]
            if not id_cols:
                raise ValueError("未找到ID列，请指定id_col参数或确保列名包含'id'")
            self.id_col_idx = id_cols[0]

        print(f"✓ ID列: [{self.id_col_idx}] {self.df.columns[self.id_col_idx]}")
        return self.id_col_idx

    def identify_language_columns(
        self,
        lang_col_indices: Optional[Dict[str, int]] = None,
        lang_col_names: Optional[Dict[str, str]] = None
    ) -> Dict[str, int]:
        """
        识别语言列

        Args:
            lang_col_indices: 语言列索引字典（优先）
            lang_col_names: 语言列名模糊匹配字典

        Returns:
            {语言名: 列索引} 字典
        """
        self.lang_cols = {}

        # 优先使用索引字典
        if lang_col_indices:
            for lang_name, col_idx in lang_col_indices.items():
                if col_idx >= len(self.df.columns):
                    print(f"⚠ 警告: 语言'{lang_name}'的列索引{col_idx}超出范围，跳过")
                    continue
                self.lang_cols[lang_name] = col_idx
                print(f"✓ 语言列（索引）: {lang_name} -> [{col_idx}] {self.df.columns[col_idx]}")

        # 使用列名模糊匹配（对于索引字典中未指定的语言）
        if lang_col_names:
            for lang_name, keyword in lang_col_names.items():
                if lang_name in self.lang_cols:
                    continue  # 已通过索引指定

                # 查找列名包含关键字的列
                matching_cols = [
                    i for i, col in enumerate(self.df.columns)
                    if keyword.lower() in col
                ]

                if matching_cols:
                    col_idx = matching_cols[0]
                    self.lang_cols[lang_name] = col_idx
                    print(f"✓ 语言列（名称匹配）: {lang_name} -> [{col_idx}] {self.df.columns[col_idx]}")
                else:
                    print(f"⚠ 警告: 未找到包含'{keyword}'的列，跳过语言'{lang_name}'")

        if not self.lang_cols:
            raise ValueError("未识别到任何语言列，请检查lang_col_indices或lang_col_names参数")

        return self.lang_cols

    def identify_comment_column(self, comment_col: Optional[Union[str, int]] = None) -> Optional[int]:
        """
        识别注释列

        Args:
            comment_col: 注释列名或索引

        Returns:
            注释列索引，如果未指定则返回None
        """
        if comment_col is None:
            print("✓ 未指定注释列")
            return None

        if isinstance(comment_col, int):
            if comment_col >= len(self.df.columns):
                raise ValueError(f"注释列索引 {comment_col} 超出范围")
            self.comment_col_idx = comment_col
        else:
            comment_col_lower = str(comment_col).lower().strip()
            if comment_col_lower not in self.df.columns:
                raise ValueError(f"找不到注释列: {comment_col}")
            self.comment_col_idx = self.df.columns.get_loc(comment_col_lower)

        print(f"✓ 注释列: [{self.comment_col_idx}] {self.df.columns[self.comment_col_idx]}")
        return self.comment_col_idx

    @staticmethod
    def escape_xml_value(value: str) -> str:
        """
        转义XML特殊字符，但保留HTML标签

        Args:
            value: 原始字符串

        Returns:
            转义后的字符串
        """
        if pd.isna(value):
            return ""

        value = str(value).strip()

        # 处理特殊的XML字符引用
        # 注意：不转义<和>，因为可能包含HTML标签
        # Android strings.xml中的HTML标签需要保留

        # 转义&（但不转义&lt; &gt; &amp; &quot; &apos;等已转义的）
        # 简化处理：只转义单独的&
        import re
        # 保护已经转义的实体
        value = re.sub(r'&(?!(lt|gt|amp|quot|apos|#\d+|#x[0-9a-fA-F]+);)', '&amp;', value)

        # 转义引号（在属性中需要，但在CDATA或文本节点中通常不需要）
        # Android strings.xml中，如果字符串包含引号，通常用\"转义
        value = value.replace('"', '\\"')

        # 保留单引号（Android中有时需要转义为\'）
        value = value.replace("'", "\\'")

        return value

    @staticmethod
    def generate_xml_content(
        string_data: List[Tuple[Optional[str], str, str]],
        format_pretty: bool = True
    ) -> str:
        """
        生成XML内容

        Args:
            string_data: [(comment, name, value), ...] 列表
            format_pretty: 是否格式化输出

        Returns:
            XML字符串
        """
        lines = ['<?xml version="1.0" encoding="utf-8"?>']
        lines.append('<resources>')

        for comment, name, value in string_data:
            # 添加注释
            if comment:
                lines.append(f'    <!-- {comment} -->')

            # 添加字符串资源
            # 转义特殊字符
            escaped_value = AndroidStringsGenerator.escape_xml_value(value)
            lines.append(f'    <string name="{name}">{escaped_value}</string>')

        lines.append('</resources>')

        return '\n'.join(lines)

    def generate_for_language(
        self,
        lang_name: str,
        lang_col_idx: int,
        output_dir: Path,
        folder_suffix: str,
        overwrite_mode: str = 'overwrite'
    ) -> Path:
        """
        为单个语言生成XML文件

        Args:
            lang_name: 语言名称
            lang_col_idx: 语言列索引
            output_dir: 输出目录
            folder_suffix: values文件夹后缀（如zh-rCN）
            overwrite_mode: 覆盖模式 'overwrite'或'append'

        Returns:
            生成的XML文件路径
        """
        # 创建values-xx文件夹
        values_folder = output_dir / f"values-{folder_suffix}"
        values_folder.mkdir(parents=True, exist_ok=True)

        xml_file = values_folder / "strings.xml"

        # 收集字符串数据
        string_data = []

        for idx, row in self.df.iterrows():
            # 获取ID
            string_id = row.iloc[self.id_col_idx]
            if pd.isna(string_id) or str(string_id).strip() == '':
                continue  # 跳过空ID

            string_id = str(string_id).strip()

            # 获取翻译内容
            value = row.iloc[lang_col_idx]
            if pd.isna(value) or str(value).strip() == '':
                continue  # 跳过空值

            value = str(value).strip()

            # 获取注释（如果有）
            comment = None
            if self.comment_col_idx is not None:
                comment_val = row.iloc[self.comment_col_idx]
                if not pd.isna(comment_val) and str(comment_val).strip():
                    comment = str(comment_val).strip()

            string_data.append((comment, string_id, value))

        # 处理追加模式
        if overwrite_mode == 'append' and xml_file.exists():
            # TODO: 实现追加逻辑（解析现有XML，合并）
            print(f"⚠ 警告: 追加模式暂未实现，将使用覆盖模式")

        # 生成XML内容
        xml_content = self.generate_xml_content(string_data)

        # 写入文件
        with open(xml_file, 'w', encoding='utf-8') as f:
            f.write(xml_content)

        print(f"✓ 已生成: {xml_file} ({len(string_data)} 条字符串)")

        return xml_file

    def generate_all(
        self,
        output_dir: Optional[Path] = None,
        lang_folder_mapping: Optional[Dict[str, str]] = None,
        overwrite_mode: str = 'overwrite'
    ) -> List[Path]:
        """
        为所有语言生成XML文件

        Args:
            output_dir: 输出目录，为空则使用CSV同目录
            lang_folder_mapping: 语言名到values文件夹后缀的映射
            overwrite_mode: 覆盖模式

        Returns:
            生成的XML文件路径列表
        """
        if output_dir is None:
            output_dir = self.input_file.parent
        else:
            output_dir = Path(output_dir)

        output_dir.mkdir(parents=True, exist_ok=True)

        generated_files = []

        for lang_name, lang_col_idx in self.lang_cols.items():
            # 确定values文件夹后缀
            if lang_folder_mapping and lang_name in lang_folder_mapping:
                folder_suffix = lang_folder_mapping[lang_name]
            else:
                # 使用默认映射或原语言名
                folder_suffix = self._get_default_folder_suffix(lang_name)

            xml_file = self.generate_for_language(
                lang_name,
                lang_col_idx,
                output_dir,
                folder_suffix,
                overwrite_mode
            )

            generated_files.append(xml_file)

        return generated_files

    @staticmethod
    def _get_default_folder_suffix(lang_name: str) -> str:
        """
        获取默认的values文件夹后缀

        Args:
            lang_name: 语言名称

        Returns:
            文件夹后缀
        """
        # 简单的默认映射
        default_mapping = {
            '中文': 'zh-rCN',
            '英文': 'en',
            '英语': 'en',
            '德语': 'de',
            '德文': 'de',
            '法语': 'fr',
            '法文': 'fr',
            '日语': 'ja',
            '日文': 'ja',
            '韩语': 'ko',
            '韩文': 'ko',
            '西班牙语': 'es',
            '意大利语': 'it',
            '葡萄牙语': 'pt',
        }

        return default_mapping.get(lang_name, lang_name.lower())


def generate_android_strings(
    input_file: str,
    id_col: Optional[Union[str, int]] = None,
    lang_col_indices: Optional[Dict[str, int]] = None,
    lang_col_names: Optional[Dict[str, str]] = None,
    comment_col: Optional[Union[str, int]] = None,
    output_dir: Optional[str] = None,
    lang_folder_mapping: Optional[Dict[str, str]] = None,
    overwrite_mode: str = 'overwrite'
) -> List[Path]:
    """
    从CSV/Excel文件生成Android多语言字符串资源

    Args:
        input_file: CSV或Excel文件路径
        id_col: ID列名或索引（可选，为空则自动查找包含'id'的列）
        lang_col_indices: 语言列索引字典（优先）
        lang_col_names: 语言列名模糊匹配字典
        comment_col: 注释列名或索引（可选）
        output_dir: 输出目录（可选，默认为CSV同目录）
        lang_folder_mapping: 语言名到values文件夹后缀的映射（可选）
        overwrite_mode: 文件覆盖模式 'overwrite'或'append'（默认'overwrite'）

    Returns:
        生成的XML文件路径列表

    Example:
        >>> generate_android_strings(
        ...     'strings.csv',
        ...     lang_col_indices={"中文": 3, "德语": 4},
        ...     lang_folder_mapping={"中文": "zh-rCN", "德语": "zh-rDE"},
        ...     output_dir='./app/src/jdo/res'
        ... )
    """
    print("=" * 60)
    print("Android 多语言字符串资源生成工具")
    print("=" * 60)

    generator = AndroidStringsGenerator(input_file)

    # 加载数据
    generator.load_data()

    # 识别各列
    generator.identify_id_column(id_col)
    generator.identify_language_columns(lang_col_indices, lang_col_names)
    generator.identify_comment_column(comment_col)

    # 生成文件
    print("\n开始生成XML文件...")
    generated_files = generator.generate_all(
        Path(output_dir) if output_dir else None,
        lang_folder_mapping,
        overwrite_mode
    )

    print("\n" + "=" * 60)
    print(f"✓ 完成！共生成 {len(generated_files)} 个文件")
    print("=" * 60)

    return generated_files


def main():
    """命令行入口函数"""
    parser = argparse.ArgumentParser(
        description='Android 多语言字符串资源自动生成工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  基本用法（自动查找ID列）:
    python generate_android_strings.py --input strings.csv --lang-indices '{"中文": 3, "德语": 4}'

  完整参数:
    python generate_android_strings.py \\
      --input strings.csv \\
      --id-col 2 \\
      --lang-indices '{"中文": 3, "德语": 4}' \\
      --lang-mapping '{"中文": "zh-rCN", "德语": "zh-rDE"}' \\
      --output-dir ./app/src/jdo/res \\
      --overwrite-mode overwrite

  使用列名匹配:
    python generate_android_strings.py \\
      --input strings.csv \\
      --lang-names '{"中文": "中", "德语": "德"}' \\
      --comment-col 5
        '''
    )

    parser.add_argument(
        '--input', '-i',
        required=True,
        help='输入的CSV或Excel文件路径'
    )

    parser.add_argument(
        '--id-col',
        type=str,
        default=None,
        help='ID列名或索引（可选，为空则自动查找包含"id"的列）'
    )

    parser.add_argument(
        '--lang-indices',
        type=str,
        default=None,
        help='语言列索引字典（JSON格式），例如: \'{"中文": 3, "德语": 4}\''
    )

    parser.add_argument(
        '--lang-names',
        type=str,
        default=None,
        help='语言列名模糊匹配字典（JSON格式），例如: \'{"中文": "中", "德语": "德"}\''
    )

    parser.add_argument(
        '--comment-col',
        type=str,
        default=None,
        help='注释列名或索引（可选）'
    )

    parser.add_argument(
        '--output-dir', '-o',
        type=str,
        default=None,
        help='输出目录（可选，默认为CSV文件同目录）'
    )

    parser.add_argument(
        '--lang-mapping',
        type=str,
        default=None,
        help='语言名到values文件夹后缀的映射（JSON格式），例如: \'{"中文": "zh-rCN", "德语": "de"}\''
    )

    parser.add_argument(
        '--overwrite-mode',
        type=str,
        choices=['overwrite', 'append'],
        default='overwrite',
        help='文件覆盖模式（默认: overwrite）'
    )

    args = parser.parse_args()

    # 解析JSON参数
    try:
        lang_col_indices = json.loads(args.lang_indices) if args.lang_indices else None
        lang_col_names = json.loads(args.lang_names) if args.lang_names else None
        lang_folder_mapping = json.loads(args.lang_mapping) if args.lang_mapping else None
    except json.JSONDecodeError as e:
        print(f"✗ JSON参数解析错误: {e}", file=sys.stderr)
        sys.exit(1)

    # 处理id_col（可能是数字或字符串）
    id_col = args.id_col
    if id_col is not None:
        try:
            id_col = int(id_col)
        except ValueError:
            pass  # 保持为字符串

    # 处理comment_col
    comment_col = args.comment_col
    if comment_col is not None:
        try:
            comment_col = int(comment_col)
        except ValueError:
            pass

    try:
        generate_android_strings(
            input_file=args.input,
            id_col=id_col,
            lang_col_indices=lang_col_indices,
            lang_col_names=lang_col_names,
            comment_col=comment_col,
            output_dir=args.output_dir,
            lang_folder_mapping=lang_folder_mapping,
            overwrite_mode=args.overwrite_mode
        )
    except Exception as e:
        print(f"\n✗ 错误: {e}", file=sys.stderr)
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
