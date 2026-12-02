import argparse


def luminance(color):
    channels = [int(color[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
              for value in channels]
    return sum(value * weight for value, weight in zip(linear, (0.2126, 0.7152, 0.0722)))


def hex_color(value):
    value = value.lstrip("#")
    if len(value) != 6 or any(character not in "0123456789abcdefABCDEF" for character in value):
        raise argparse.ArgumentTypeError("请输入六位十六进制颜色，例如 604c43")
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("foreground", type=hex_color)
    parser.add_argument("background", type=hex_color)
    args = parser.parse_args()
    darker, lighter = sorted((luminance(args.foreground), luminance(args.background)))
    ratio = (lighter + 0.05) / (darker + 0.05)
    print(f"{ratio:.2f}:1；普通文本 4.5:1 门槛：{'达到' if ratio >= 4.5 else '未达到'}")


if __name__ == "__main__":
    main()
