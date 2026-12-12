import datetime
import warnings
from pathlib import Path
warnings.simplefilter(action='ignore', category=FutureWarning)

# dash and plotly
import dash
from dash import Dash, html, dcc, Input, Output, callback
import plotly.express as px
import plotly.graph_objects as go

# data
import pandas as pd
from datetime import date
import calendar
from PIL import Image

from app.stats import get_new_artists, gen_word_cloud

pd.options.mode.chained_assignment = None


# register page in app
dash.register_page(__name__, path="/",
                   title='SoniCollecti',
                   name='SoniCollecti')

# sun = ('rgb(243, 231, 155)',
# 'rgb(245, 223, 149)',
# 'rgb(246, 214, 144)',
# 'rgb(248, 206, 138)',
# 'rgb(250, 197, 133)',
# 'rgb(249, 186, 130)',
# 'rgb(249, 177, 129)',
# 'rgb(248, 169, 127)',
# 'rgb(248, 160, 126)',
# 'rgb(245, 152, 128)',
# 'rgb(242, 144, 130)',
# 'rgb(238, 134, 132)',
# 'rgb(234, 126, 134)',
# 'rgb(227, 120, 138)',
# 'rgb(220, 114, 141)',
# 'rgb(213, 108, 144)',
# 'rgb(206, 102, 147)',
# 'rgb(192, 98, 151)',
# 'rgb(181, 95, 154)',
# 'rgb(170, 92, 157)',
# 'rgb(158, 89, 160)',
# 'rgb(141, 87, 161)',
# 'rgb(125, 86, 163)',
# 'rgb(104, 84, 164)')
sun = (
'rgb(104, 84, 164)',
'rgb(141, 87, 161)',
'rgb(170, 92, 157)',
'rgb(192, 98, 151)',
'rgb(213, 108, 144)',
'rgb(227, 120, 138)',
'rgb(238, 134, 132)',
'rgb(245, 152, 128)',
'rgb(248, 169, 127)',
'rgb(249, 186, 130)',
'rgb(248, 206, 138)',
'rgb(245, 223, 149)',
'rgb(243, 231, 155)',
'rgb(245, 223, 149)',
'rgb(248, 206, 138)',
'rgb(249, 186, 130)',
'rgb(248, 169, 127)',
'rgb(245, 152, 128)',
'rgb(238, 134, 132)',
'rgb(227, 120, 138)',
'rgb(213, 108, 144)',
'rgb(192, 98, 151)',
'rgb(170, 92, 157)',
'rgb(141, 87, 161)')

class MainDash:
    def __init__(self):
        self.df = pd.read_csv(Path(__file__).parents[2] / "data/combined/combined.csv")

        # conversions
        self.df["time_local"] = pd.to_datetime(self.df["time_local"])
        self.df["time_gmt"] = pd.to_datetime(self.df["time_gmt"])

        # dates and times
        self.df["date"] = self.df["time_gmt"].dt.date
        self.df["year-month"] = self.df["time_gmt"].dt.to_period('M')
        self.df["month-year"] = self.df["year-month"].dt.strftime("%b-%Y")
        self.df["fom"] = self.df["month-year"].apply(
            lambda d: datetime.datetime.strptime(d, "%b-%Y").date())
        self.df["year"] = self.df["time_gmt"].dt.year
        self.df["hour"] = self.df["time_gmt"].dt.hour

    def create_listen_duration_fig(self, start_date: datetime.date, end_date: datetime.date, freq: str = 'Monthly'):
        if freq == 'Monthly':
            month_group_sums = self.df.groupby(["month-year", "fom"])["duration"].agg(hours=lambda d: round(sum(d) / 3.6e6, 2), minutes=lambda d: sum(d) // 6e4).reset_index().sort_values("fom")
            customdata = month_group_sums["hours"].values
            fig = px.bar(month_group_sums, x='month-year', y='minutes',
                         hover_data={'month-year': False},
                         labels={"minutes": "Listen Time (minutes)",
                                 "month-year": "Month-Year"})

            fig.update_traces(customdata=customdata, hovertemplate="minutes: %{y:d}<br>hours: %{customdata:.2f}<extra></extra>")
        return fig

    # def create_listen_time_fig(self, start_date: datetime.date, end_date: datetime.date):
    #     start_date = pd.Timestamp(start_date)
    #     end_date = pd.Timestamp(end_date)
    #
    #     dff = self.df[self.df["time_local"].between(start_date, end_date)]
    #     dff_time_sums = dff["hour"].value_counts().reindex(range(0,24), fill_value=0).reset_index().sort_values("hour")
    #
    #     fig = go.Figure(data=[go.Pie(values=dff_time_sums['count'],
    #                                  labels=dff_time_sums['hour'],
    #                                  direction="clockwise",
    #                                  sort=False,
    #                                  showlegend=False,
    #                                  marker=dict(colors=sun),
    #                                  textfont=dict(color='#000000')
    #                                  )])
    #
    #     fig = px.bar_polar(dff_time_sums, r="count", theta=dff_time_sums["hour"] * 15,  color_discrete_sequence=sun)
    #
    #     # fig.update_traces(textinfo='label')
    #
    #     return fig

    def create_new_artists_wc_fig(self, start_date: datetime.date, end_date: datetime.date):
        new_artists = get_new_artists(self.df, start_date, end_date)
        wc = gen_word_cloud(new_artists)

        return Image.fromarray(wc.to_array()) if wc is not None else None

# kind of like a dash page reload callback when used with multipage app
# if you just create a "layout" variable, it doesn't reload
def layout():
    global main_dash
    main_dash = MainDash()

    time_now = datetime.datetime.now()
    month_start = datetime.datetime(time_now.year, time_now.month, 1)
    month_end = datetime.datetime(time_now.year, time_now.month, calendar.monthrange(time_now.year, time_now.month)[1])

    listen_duration_fig = main_dash.create_listen_duration_fig(datetime.datetime(1900, 1, 1).date(), datetime.datetime(3000, 1, 1).date())
    # listen_time_fig = main_dash.create_listen_time_fig(datetime.datetime(1900, 1, 1).date(), datetime.datetime(3000, 1, 1).date())
    new_artists_wc_fig = main_dash.create_new_artists_wc_fig(month_start.date(), month_end.date())

    hlayout = html.Div(children=[
        html.H1(children="Statz"),
        html.Div(children=[
        dcc.Graph(
            id='listen-dur',
            figure=listen_duration_fig
        ),
        # dcc.Graph(id='listen-time',
        #           figure=listen_time_fig
        # )
        ]),
        html.Center(html.Img(src=new_artists_wc_fig)) if new_artists_wc_fig is not None else None
    ])
    return hlayout


if __name__ == "__main__":
    df = pd.read_csv("data/combined/combined.csv")
    df["time_local"] = pd.to_datetime(df["time_local"])
    df["time_gmt"] = pd.to_datetime(df["time_gmt"])

    # dates
    df["date"] = df["time_local"].dt.date
    df["year-month"] = df["time_local"].dt.to_period('M')
    df["month-year"] = df["year-month"].dt.strftime("%b-%Y")
    df["year"] = df["time_local"].dt.year

    month_group_sums = df.groupby("month-year")["duration"].transform(lambda d: round(sum(d) / 3.6e6, 2)).reset_index()