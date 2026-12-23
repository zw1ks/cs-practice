import matplotlib.pyplot as plt
import numpy as np

from load_data import ROOT, load_data


def average(values):
    return sum(values) / len(values)


def group_sales(games, field):
    # В словаре каждому жанру или году соответствует список тиражей.
    groups = {}
    for game in games:
        key = game[field]
        if key is not None:
            if key not in groups:
                groups[key] = []
            groups[key].append(game["Global_Sales"])
    return groups


def totals(groups):
    return {key: sum(values) for key, values in groups.items()}


def regional_sales(games):
    # Сначала складываем продажи двух регионов для каждого релиза.
    return [g["NA_Sales"] + g["EU_Sales"] for g in games]


def summary(games, genres, years):
    values = [g["Global_Sales"] for g in games]
    by_genre = totals(genres)
    by_year = totals(years)
    means = {genre: average(sales) for genre, sales in genres.items()}
    leader = max(by_genre, key=by_genre.get)
    best_mean = max(means, key=means.get)
    peak = max(by_year, key=by_year.get)
    unknown = [g["Global_Sales"] for g in games if g["Year"] is None]

    lines = [
        "ПРОДАЖИ ВИДЕОИГР • тиражи в миллионах копий",
        f"Строк без заголовка — {len(games)}",
        f"Жанров — {len(genres)}",
        f"Общий тираж — {sum(values):.2f}",
        f"Средний тираж релиза — {average(values):.4f}",
        f"Лидер по сумме — {leader} ({by_genre[leader]:.2f})",
        f"Лидер по среднему — {best_mean} ({means[best_mean]:.4f})",
        f"Максимум по году выпуска — {peak} ({by_year[peak]:.2f})",
        f"Среднее по сумме NA_Sales + EU_Sales — {average(regional_sales(games)):.4f}",
        "",
        "Жанр             Релизов      Сумма    Среднее     Доля",
    ]
    total = sum(values)
    for genre in sorted(by_genre, key=by_genre.get, reverse=True):
        sales = by_genre[genre]
        lines.append(f"{genre:<16}{len(genres[genre]):>8}{sales:>11.2f}"
                     f"{means[genre]:>11.4f}{sales / total:>9.2%}")

    lines.extend([
        "",
        f"Разница сумм (Action − Platform) — {by_genre['Action'] - by_genre['Platform']:.2f}",
        f"Разница средних (Platform − Action) — {means['Platform'] - means['Action']:.4f}",
        "",
        "Год выпуска     Релизов      Сумма",
    ])
    for year in sorted(by_year):
        lines.append(f"{year:<14}{len(years[year]):>9}{by_year[year]:>11.2f}")
    lines.append(f"Без года      {len(unknown):>9}{sum(unknown):>11.2f}")
    return lines


def numpy_results(games):
    values = np.array([g["Global_Sales"] for g in games])
    # Маска оставляет только тиражи, строго превышающие среднее.
    above_average = values[values > values.mean()]

    # Каждая строка — один релиз, столбцы — Северная Америка и Европа.
    table = np.array([[g["NA_Sales"], g["EU_Sales"]] for g in games])
    return [
        "",
        "NumPy",
        f"Форма массива Global_Sales — {values.shape}",
        f"Среднее — {values.mean():.4f}",
        f"Максимум — {values.max():.2f}",
        f"Релизов выше среднего — {len(above_average)}",
        f"Форма таблицы — {table.shape}",
        "Первые три строки (NA_Sales, EU_Sales)",
        str(table[:3, :2]),
    ]


BLUE = "#2957AF"
TEAL = "#007F79"
INK = "#162E4B"
ACCENT = "#D95829"


def figure(title, subtitle, xlabel, ylabel):
    fig, ax = plt.subplots(figsize=(10, 5.5))
    fig.text(0.125, 0.99, title, size=18, weight="bold", color=INK)
    fig.text(0.125, 0.93, subtitle, size=11, color="#455E78")
    ax.set_xlabel(xlabel, labelpad=10, color=INK)
    ax.set_ylabel(ylabel, labelpad=10, color=INK)
    ax.tick_params(colors=INK, length=0, pad=6)
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DFE6EF")
    return fig, ax


def save(fig, name):
    folder = ROOT / "charts"
    folder.mkdir(exist_ok=True)
    fig.savefig(folder / name, dpi=160, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)


def year_chart(by_year):
    fig, ax = figure(
        "Мировой тираж игр по году выпуска",
        "Каждая точка объединяет продажи всех релизов одного года за весь доступный период.",
        "Год выпуска", "Тираж, млн копий")
    # Пропуск в линии отмечает годы без записей.
    years = list(range(min(by_year), max(by_year) + 1))
    sales = [by_year.get(year, np.nan) for year in years]
    ax.plot(years, sales, color=BLUE, marker="o", markersize=4, linewidth=2.3)
    ax.fill_between(years, sales, color=BLUE, alpha=0.08)
    peak = max(by_year, key=by_year.get)
    ax.scatter(peak, by_year[peak], s=70, color=ACCENT, zorder=3)
    ax.annotate(f"{peak} г.   •   {by_year[peak]:.2f} млн",
                (peak, by_year[peak]), xytext=(-10, 10), textcoords="offset points",
                ha="right", color=ACCENT, weight="bold")
    ax.set_ylim(-0.02 * by_year[peak], 1.16 * by_year[peak])
    ax.set_xticks(years[::5])
    save(fig, "01_year.png")


def genre_chart(by_genre):
    fig, ax = figure(
        "Мировой тираж по жанрам",
        "В сумму входят все платформы, в том числе релизы без указанного года.",
        "Тираж, млн копий", "Жанр")
    genres = sorted(by_genre, key=by_genre.get, reverse=True)
    sales = [by_genre[g] for g in genres]
    colors = [TEAL if genre == "Platform" else BLUE for genre in genres]
    bars = ax.barh(genres, sales, color=colors, height=0.66)
    ax.bar_label(bars, fmt="%.2f", padding=5, color=INK)
    ax.invert_yaxis()
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#DFE6EF")
    ax.set_xlim(0, max(sales) * 1.14)
    save(fig, "02_genre.png")


def histogram(games):
    values = np.array([g["Global_Sales"] for g in games])
    fig, ax = figure(
        "Как распределены тиражи релизов",
        "Ширина интервалов растёт вдвое. Вертикальная линия показывает среднее.",
        "Мировой тираж, млн копий (логарифмическая шкала)", "Число релизов")
    # Интервалы в миллионах копий от 0,01 до верхней границы выборки.
    bins = [values.min()]
    while bins[-1] < values.max():
        bins.append(bins[-1] * 2)
    ax.hist(values, bins=bins, color=TEAL, edgecolor="white", linewidth=1.5)
    ax.set_xscale("log")
    ax.set_xticks(bins[::2], [f"{v:g}" for v in bins[::2]])
    ax.axvline(values.mean(), color=ACCENT, linewidth=2, linestyle="--")
    ax.text(values.mean() * 1.15, ax.get_ylim()[1] * 0.9,
            f"Среднее {values.mean():.3f} млн", color=ACCENT, weight="bold")
    save(fig, "03_distribution.png")


def scatter(games):
    na = [g["NA_Sales"] for g in games]
    eu = [g["EU_Sales"] for g in games]
    fig, ax = figure(
        "Продажи в Северной Америке и Европе",
        "Точка обозначает релиз. Выше пунктира продажи в Европе больше.",
        "Северная Америка, млн копий", "Европа, млн копий")
    # Корневая шкала сохраняет нулевые значения и разделяет малые тиражи.
    ticks = [0, 0.1, 0.5, 1, 2, 4, 8, 16, 25, 36]
    ax.set_xscale("function", functions=(np.sqrt, np.square))
    ax.set_yscale("function", functions=(np.sqrt, np.square))
    ax.set_xticks(ticks)
    ax.set_yticks(ticks[:-1])
    ax.set_xlim(0, max(na) * 1.06)
    ax.set_ylim(0, max(eu) * 1.08)
    ax.scatter(na, eu, s=17, alpha=0.28, color=BLUE, linewidths=0, clip_on=False)
    ax.plot([0, max(eu)], [0, max(eu)], "--", color=ACCENT, linewidth=1.5)
    ax.text(0.98, 0.04, "Обе шкалы корневые", transform=ax.transAxes,
            ha="right", color=INK)
    save(fig, "04_regions.png")


def main():
    games = load_data()
    genres = group_sales(games, "Genre")
    years = group_sales(games, "Year")
    lines = summary(games, genres, years) + numpy_results(games)
    text = "\n".join(lines) + "\n"
    print(text, end="")
    folder = ROOT / "results"
    folder.mkdir(exist_ok=True)
    (folder / "answers.txt").write_text(text, encoding="utf-8")

    year_chart(totals(years))
    genre_chart(totals(genres))
    histogram(games)
    scatter(games)


if __name__ == "__main__":
    main()
