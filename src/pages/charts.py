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

# def load_chart_boxes(self):
#     title_label = QtWidgets.QLabel("Chart Generator")
#     generate_button = QtWidgets.QPushButton("Generate Chart")
#     layout_chart_buttons = QtWidgets.QHBoxLayout(self)
#     layout_chart_buttons.setContentsMargins(0, 0, 0, 0)
#
#     chart_type_label = QtWidgets.QLabel("Chart Type")
#     self.chart_type_combo  = QtWidgets.QComboBox()
#     self.chart_type_combo.addItems(self.chart_options)
#
#     start_label = QtWidgets.QLabel("Start Date")
#     self.chart_start_entry = QtWidgets.QDateEdit()
#     self.chart_start_entry.setDate(QtCore.QDate(self.df[f"time_{self.tz_combo.currentText().lower()}"].min()))
#
#     end_label = QtWidgets.QLabel("End Date")
#     self.chart_end_entry = QtWidgets.QDateEdit()
#     self.chart_end_entry.setDate(QtCore.QDate(self.df[f"time_{self.tz_combo.currentText().lower()}"].max()))
#
#     grid_rows_label = QtWidgets.QLabel("# of Rows")
#     self.grid_rows_entry = QtWidgets.QLineEdit("3")
#
#     grid_cols_label = QtWidgets.QLabel("# of Columns")
#     self.grid_cols_entry = QtWidgets.QLineEdit("3")
#
#     # add widget to layout
#     self.chart_layout.addWidget(title_label, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(generate_button, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(chart_type_label, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(self.chart_type_combo, alignment=QtCore.Qt.AlignTop)
#
#     layout_chart_buttons.addWidget(start_label, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(self.chart_start_entry, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(end_label, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(self.chart_end_entry, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(grid_rows_label, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(self.grid_rows_entry, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(grid_cols_label, alignment=QtCore.Qt.AlignTop)
#     layout_chart_buttons.addWidget(self.grid_cols_entry, alignment=QtCore.Qt.AlignTop)
#
#     generate_button.clicked.connect(self.generate_chart)
#     self.chart_layout.addLayout(layout_chart_buttons)
#
#     top_chart(df=self.df,
#               date_start=pd.to_datetime(self.chart_start_entry.text()),
#               date_end=pd.to_datetime(self.chart_end_entry.text()),
#               chart_type=self.chart_type_combo.currentText(),
#               grid_size=(int(self.grid_rows_entry.text()), int(self.grid_cols_entry.text())),
#               tz=self.tz_combo.currentText())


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
        html.Div(children=[html.Img(id='chart-img', src=None, style={'display': 'block', 'margin-left': 'auto', 'margin-right': 'auto',
                                                                     'height': '60vh', 'width': '35%',
                                                                     'background-size': 'cover'})])
    ])

    return page_layout


@callback(
    Output('save-switch-b', 'on'),
    Input('save-switch-b', 'on'))
def update_switch_state(on):
    return on

@callback(
    Output('chart-img', 'src'),
    Input('generate-chart-button', 'n_clicks'),
    State('chart-date-picker-range', 'start_date'),
    State('chart-date-picker-range', 'end_date'),
    State('ct-drop', 'value'),
    State('chart-row-input', 'value'),
    State('chart-col-input', 'value'),
    State('tz-drop', 'value'),
    State('save-switch-b', 'on'),
    running=[(Output("generate-chart-button", "disabled"), True, False)])
def generate_chart(n_clicks, start_date, end_date, chart_type, rows, cols, tz, on):
    if n_clicks > 0:
        img = top_chart(df,
                        date_start=start_date,
                        date_end=end_date,
                        chart_type=chart_type,
                        grid_size=(int(rows), int(cols)),
                        tz=tz,
                        save=on)

        return img