from dash import Dash, html, dash_table, dcc

# Configure the necessary Python module imports
import dash_leaflet as dl
from dash.dependencies import Input, Output

import plotly.express as px

# Configure the pandas library
import pandas as pd

# import the library used for querying the MongoDB
import CRUD_Operations as mongo_driver

# used for the image
import base64

###########################
# Data Manipulation / Model
###########################

username = "aacuser"
password = "Password123!"
host = "localhost"
port = 27017
database = "AAC"
collection = "animals"

# Connect to database via CRUD Module
shelter = mongo_driver.AnimalShelter(username, password, host, port, database, collection)

# class read method must support return of list object and accept projection json input
# sending the read method an empty document requests all documents be returned
df = pd.DataFrame.from_records(shelter.read({}))

# MongoDB v5+ is going to return the '_id' column and that is going to have an
# invlaid object type of 'ObjectID' - which will cause the data_table to crash - so we remove
# it in the dataframe here. The df.drop command allows us to drop the column. If we do not set
# inplace=True - it will reeturn a new dataframe that does not contain the dropped column(s)
df.drop(columns=['_id'], inplace=True)

## Debug
# print(len(df.to_dict(orient='records')))
# print(df.columns)

#########################
# Dashboard Layout / View
#########################
app = Dash('Grazioso Salvare Shelter Dashboard')

# Add in Grazioso Salvare’s logo
image_filename = 'GraziosoLogo.png'
encoded_image = base64.b64encode(open(image_filename, 'rb').read())

dash_data_table = dash_table.DataTable(
    id='datatable-id',
    columns=[
        {"name": i, "id": i, "deletable": False, "selectable": True} for i in df.columns
    ],
    data=df.to_dict('records'),
    filter_action='native',
    sort_action='native',
    row_selectable='single',
    selected_columns=[],
    selected_rows=[0],
    page_size=10,
)

dash_header = html.Header(className ='header_row', style={'width': 750, 'display' : 'flex', 'justify-content':
                                                        'space-between', 'align-items':'center'},
                children=[
                  html.Img(src='data:image/png;base64,{}'.format(encoded_image.decode()), width=100),
                  html.B(html.H1('Animal Shelters Data'), style={'text-align': 'center'})
                ],
                )

app.layout = html.Div([
    html.Div(id='hidden-div', style={'display': 'none'}),
    html.A(dash_header,
           href = "https://www.snhu.edu",
           target="_blank",
           ),
    html.Hr(),
    html.Div(html.B(html.P('Select an option below to filter the data table!'))),
    dcc.RadioItems(options=['Water Rescue', 'Mountain Rescue', 'Disaster Rescue', 'Reset'],
                   id='radio-control-for-filtering'),
    dash_data_table,
    html.Br(),
    html.Hr(),
    html.Div(className='visual-data', style={'display' : 'flex'},
             children=[
                html.Div(id='graph-control'),
                html.Div(id='map-id', className='col s12 m6')
             ]),
    html.Footer(html.B(html.P('Author: Kellie Peters')), style={ 'justify-content': 'left' } )
])

#############################################
# Interaction Between Components / Controller
#############################################
@app.callback(Output('datatable-id','data'),
              [Input('radio-control-for-filtering', 'value')])
def update_dashboard(filter_type):
       filtered_df = df
       if filter_type == 'Water Rescue':
           filtered_df = pd.DataFrame.from_records(
           shelter.read({"animal_type": "Dog", "breed": {"$in": ["Labrador Retriever Mix", "Chesapeake Bay Retriever", "Newfoundland"]},
                         "sex_upon_outcome":"Intact Female","age_upon_outcome_in_weeks":{"$gte":26},"age_upon_outcome_in_weeks":{"$lte":156}}))
       elif filter_type == 'Mountain Rescue':
           filtered_df = pd.DataFrame.from_records(
           shelter.read({"animal_type": "Dog", "breed": {"$in": ["German Shepherd", "Alaskan Malamute",
                                                                 "Old English Sheepdog", "Siberian Husky", "Rottweiler"]},
                         "sex_upon_outcome":"Intact Male","age_upon_outcome_in_weeks":{"$gte":26},"age_upon_outcome_in_weeks":{"$lte":156}}))
       elif filter_type == 'Disaster Rescue':
           filtered_df = pd.DataFrame.from_records(
           shelter.read({"animal_type": "Dog", "breed": {"$in": ["Doberman Pinsch", "German Shepherd",
                                                                 "Golden Retriever", "Bloodhound", "Rottweiler"]},
                         "sex_upon_outcome":"Intact Male","age_upon_outcome_in_weeks":{"$gte":20},"age_upon_outcome_in_weeks":{"$lte":300}}))
       else:
           filtered_df = pd.DataFrame.from_records(shelter.read({}))

       filtered_df.drop(columns=['_id'], inplace=True)

       data=filtered_df.to_dict('records')

       return data

# Display the breeds of animal based on quantity represented in
# the data table
@app.callback(
    Output('graph-control', "children"),
    [Input('datatable-id', "derived_virtual_data")])
def update_graphs(viewData):
    dff = pd.DataFrame.from_dict(viewData)
    if viewData is None or len(viewData) == 0:
        return html.Div("No data available to display on map.")
    return[
       dcc.Graph(
           figure = px.pie(dff, names='breed', title='Preferred Animals')
       )
    ]

# This callback will highlight a row on the data table
@app.callback(
    Output('datatable-id', 'style_data_conditional'),
    [Input('datatable-id', 'selected_rows')]
)
def update_styles(selected_rows):
    if selected_rows is None:
        return []
    return [{
        'if': {'row_index': i},
        'backgroundColor': 'yellow'
    } for i in selected_rows]


# This callback will update the geo-location chart for the selected data entry
# derived_virtual_data will be the set of data available from the datatable in the form of
# a dictionary.
# derived_virtual_selected_rows will be the selected row(s) in the table in the form of
# a list. For this application, we are only permitting single row selection so there is only
# one value in the list.
# The iloc method allows for a row, column notation to pull data from the datatable
@app.callback(
    Output('map-id', "children"),
    [Input('datatable-id', "derived_virtual_data"),
     Input('datatable-id', "derived_virtual_selected_rows")])
def update_map(viewData, index):
    if viewData is None or len(viewData) == 0:
        return html.Div("No data available to display on map.")

    dff = pd.DataFrame.from_dict(viewData)
    # Because we only allow single row selection, the list can be converted to a row index here
    if not index:
        row = 0
    else:
        row = index[0]

    # Austin TX is at [30.75,-97.55]

    return [
        dl.Map(style={'width': '600px', 'height': '500px'},
               center=[30.75, -97.55], zoom=10, children=[
                dl.TileLayer(id="base-layer-id"),
                # Marker with tool tip and popup
                # Column 13 and 14 define the grid-coordinates for the map
                # Column 4 defines the breed for the animal
                # Column 9 defines the name of the animal
                dl.Marker(position=[dff.iloc[row, 13], dff.iloc[row, 14]],
                          children=[html.H1(dl.Tooltip(dff.iloc[row, 4])),
                                    dl.Popup([
                                        html.B(html.P("My Name is:")),
                                        html.Div(html.H2(dff.iloc[row, 9]), style={'text-align': 'center', 'color': 'green'})
                                    ])
                                    ])
            ])
    ]


app.run(debug=True)
