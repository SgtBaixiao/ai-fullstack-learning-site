"""Compare constant predictions on two fixed sets of reading times."""
from argparse import ArgumentParser
from statistics import mean

TRAIN = (8, 10, 12)
VALIDATION = (14, 16)


def mse(values, prediction):
    return mean((value - prediction) ** 2 for value in values)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--candidates', type=int, nargs='+', default=[8, 10, 12, 15])
    args = parser.parse_args()
    baseline = mean(TRAIN)
    print(f'train={TRAIN} validation={VALIDATION} train_mean={baseline:g}')
    print('prediction  train_mse  validation_mse  unit=min^2')
    for prediction in dict.fromkeys([*args.candidates, baseline]):
        print(f'{prediction:>10g}  {mse(TRAIN, prediction):>9.2f}  '
              f'{mse(VALIDATION, prediction):>14.2f}')


if __name__ == '__main__':
    main()
