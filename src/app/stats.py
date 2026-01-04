import numpy as np
import pandas as pd
from wordcloud import WordCloud
from collections import Counter
from typing import Union
from pathlib import Path
import re
import datetime

def get_new_artists(df: pd.DataFrame, start_date: Union[datetime.date, str] = None, end_date: Union[datetime.date, str] = None, tz="gmt"):
    ts = f"time_{tz}"
    df[ts] = pd.to_datetime(df[ts])

    start_date = pd.to_datetime(start_date).date() if start_date is not None else \
        pd.to_datetime(df[ts].max().to_numpy().astype('datetime64[M]')).date()
    end_date = pd.to_datetime(end_date).date() if end_date is not None else \
        (pd.to_datetime(df[ts].max()) + pd.tseries.offsets.MonthEnd(0)).date()

    df[ts] = df[ts].dt.date

    # now = datetime.datetime.now()
    # this_month = datetime.datetime(now.year, now.month, 1)
    old_artists = set(df[df[ts] < start_date]["artist"].unique())

    new_artists = sorted(list(set(df[df[ts].between(start_date, end_date)]["artist"].unique()).difference(old_artists)))

    return df[(df[ts].between(start_date, end_date)) & (df["artist"].isin(new_artists))]["artist"].value_counts().to_dict()

def gen_word_cloud(word_object: Union[str, list, dict], width: int = 1280, height: int = 600, bg_color: str="white"):
    if isinstance(word_object, list) or isinstance(word_object, dict) and len(word_object) > 0:
        wcc = Counter(word_object) if isinstance(word_object, list) else word_object
        wordcloud = WordCloud(width=width, height=height,
                              background_color=bg_color,
                              font_path=(Path(__file__).parents[2] / "static/NotoSansTC-Regular.ttf").as_posix()).generate_from_frequencies(wcc)
    elif isinstance(word_object, str):
        wordcloud = WordCloud(width=width, height=height,
                              background_color=bg_color,
                              font_path=(Path(__file__).parents[2] / "static/NotoSansTC-Regular.ttf").as_posix()).generate(word_object)
    else:
        return None
        # raise TypeError("type of word_object must be one of {str, list, dict}")
    return wordcloud


if __name__ == "__main__":
    df = pd.read_csv("../../data/combined/combined.csv")
    test = get_new_artists(df, start_date="2025-02-01", end_date="2025-02-28")
    print(test)

    wc = gen_word_cloud(test)
