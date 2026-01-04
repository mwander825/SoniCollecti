from pathlib import Path
import dash

import plotly.express as px
from dash import dash_table, html, dcc, Input, Output, State, callback
import dash_daq as daq
import datetime
import calendar

import pandas as pd
import os

from src.app.pp_cleaning import load_data
from src.app.taptop import top_chart

# register page in app
dash.register_page(__name__,
                   title='Top Charts',
                   name='Top Charts')

df = pd.read_csv(Path(__file__).parents[2] / "data/combined/combined.csv")

time_now = datetime.datetime.now()

# conversions
df["time_local"] = pd.to_datetime(df["time_local"])
df["time_gmt"] = pd.to_datetime(df["time_gmt"])

# dates and times
df["date"] = df["time_local"].dt.date

chart_options = ["Artist", "Album", "Track"]
tz_options = ["Local", "GMT"]

def layout():


    page_layout = html.Div(children=[
        html.Div(children=[
            dcc.Dropdown(options=tz_options, value=tz_options[0], clearable=False, searchable=False, id='tz-drop',style={'width': "80px"}),
            dcc.Dropdown(options=chart_options, value=chart_options[0], clearable=False, searchable=False, id='ct-drop', style={'width': "80px"}),
            dcc.Input(id='chart-row-input', value=3, type='number', placeholder="# of rows", style={'width': "80px"}),
            dcc.Input(id='chart-col-input', value=3, type='number', placeholder="# of cols", style={'width': "80px"}),
            html.Button('Generate Chart', id='generate-chart-button', n_clicks=0, style={'width': "120px"}),
        ], style={'display': 'flex', 'width': '100%'}),
        html.Div(children=[dcc.DatePickerRange(
                id='chart-date-picker-range',
                minimum_nights=0,
                start_date=datetime.datetime(time_now.year, time_now.month, 1),
                min_date_allowed=df["date"].min(),
                max_date_allowed=df["date"].max(),
                end_date=datetime.datetime(time_now.year, time_now.month,
                                           calendar.monthrange(time_now.year, time_now.month)[1])),
        daq.BooleanSwitch(id='save-switch-b',
                          on=True,
                          label="Save?",
                          labelPosition="top",
                          persistence=True,
                          persistence_type='memory',
                          style={"display": "inline-block"}),], style={'display': 'flex', 'width': '100%'}),
        html.Div(children=[html.Img(id='chart-img', src=None, n_clicks=0, style={'display': 'none', 'margin-left': 'auto', 'margin-right': 'auto',
                                                                     'height': '60vh', 'width': '35%',
                                                                     'cursor': ''})])
    ])

    return page_layout


@callback(
    Output('save-switch-b', 'on'),
    Input('save-switch-b', 'on'))
def update_switch_state(on):
    return on

@callback(
    Output('chart-img', 'style', allow_duplicate=True),
    Input('chart-img', 'n_clicks'),
    State('chart-img', 'style'),
    prevent_initial_call=True)
def change_image_size(n_clicks, style):
    if n_clicks % 2:
        style['width'] = '100%'
        style['height'] = '100%'
    else:
        style['width'] = '35%'
        style['height'] = '60vh'
    return style

@callback(
    Output('chart-img', 'src'),
    Output('chart-img', 'style', allow_duplicate=True),
    Input('generate-chart-button', 'n_clicks'),
    State('chart-date-picker-range', 'start_date'),
    State('chart-date-picker-range', 'end_date'),
    State('ct-drop', 'value'),
    State('chart-row-input', 'value'),
    State('chart-col-input', 'value'),
    State('tz-drop', 'value'),
    State('save-switch-b', 'on'),
    State('chart-img', 'style'),
    running=[(Output("generate-chart-button", "disabled"), True, False)],
    prevent_initial_call=True)
def generate_chart(n_clicks, start_date, end_date, chart_type, rows, cols, tz, on, style):
    if n_clicks > 0:
        img = top_chart(df,
                        date_start=start_date,
                        date_end=end_date,
                        chart_type=chart_type,
                        grid_size=(int(rows), int(cols)),
                        tz=tz,
                        save=on)
        style['display'] = 'block'
        style['cursor'] = 'pointer'

        return img, style
