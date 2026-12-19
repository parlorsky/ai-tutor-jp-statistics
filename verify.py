"""教材のCSVの形式、行順、集計結果を検算する。"""
import csv
from fractions import Fraction
from pathlib import Path


def load(name, header, keys):
    with Path(__file__).with_name(name).open(encoding="utf-8-sig", newline="") as data:
        rows = list(csv.reader(data))
    if not rows or rows[0] != header.split(","):
        raise ValueError(f"{name} の見出しを確認してください")
    if [tuple(row[:2]) for row in rows[1:]] != keys:
        raise ValueError(f"{name} の行数、行順、分類を確認してください")
    for line, row in enumerate(rows[1:], 2):
        if len(row) != 4 or not all(value.isdecimal() for value in row[2:]):
            raise ValueError(f"{name} の {line} 行目の列数と数値を確認してください")
        count, value = map(int, row[2:])
        if count <= 0 or (name == "sorting.csv" and value > count):
            raise ValueError(f"{name} の {line} 行目の個数または便数が不正です")
        yield count, value


def verify(name, header, groups, categories, share, expected):
    keys = [(group, category) for group in groups for category in categories]
    rows = list(load(name, header, keys))
    for group, (first, second), reference in zip(groups, (rows[:2], rows[2:]), expected):
        (n, a), (m, b) = first, second
        if name == "sorting.csv":
            a, b = Fraction(100 * a, n), Fraction(100 * b, m)
        total = n * a + m * b
        observed = Fraction(total, n + m)
        adjusted = share * a + (1 - share) * b
        if (n, m, a, b, observed, adjusted) != reference:
            raise ValueError(f"{name} の {group} の入力または計算結果が教材と一致しません")
        print(f"{group}  実績 {float(observed):.1f}  割合をそろえた場合 {float(adjusted):.1f}")


if __name__ == "__main__":
    print("所要時間（分）")
    verify("routes.csv", "経路,時間帯,運行回数,平均所要時間（分）", "AB", ("朝", "昼"),
           Fraction(6, 10), [(30, 10, 18, 12, Fraction("16.5"), Fraction("15.6")),
                             (8, 32, 20, 14, Fraction("15.2"), Fraction("17.6"))])
    print("正解率（%）")
    verify("sorting.csv", "装置,形状,検査個数,正しく仕分けた個数", "XY", ("箱", "筒"),
           Fraction(7, 10), [(10, 40, 90, 60, 66, 81), (30, 20, 80, 50, 68, 71)])
