import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np

# Load dataset
df = pd.read_csv("cleaned_data.csv")
df["Population_millions"] = df["Population"] / 1e6

app = dash.Dash(__name__)
server = app.server  # for deployment

# Modern dark theme colors
BACKGROUND = "#0e1a2b"
CARD_BACKGROUND = "#16223d"
TEXT_COLOR = "#ffffff"
ACCENT_COLOR = "#1f77b4"
POSITIVE_COLOR = "#2ecc71"
NEGATIVE_COLOR = "#e74c3c"
NEUTRAL_COLOR = "#f39c12"
GRID_COLOR = "#1c2e4a"

# Color palette for charts
COLOR_PALETTE = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", 
                 "#9467bd", "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22"]

# Layout
app.layout = html.Div([
    # CSS for custom styling
    html.Link(
        rel='stylesheet',
        href='https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css'
    ),
    
    # Main container
    html.Div(style={
        "backgroundColor": BACKGROUND, 
        "color": TEXT_COLOR, 
        "minHeight": "100vh",
        "padding": "20px",
        "overflowX": "hidden"
    }, children=[
        # Header
        html.Div([
            html.H1("South Africa: Population & Unemployment Dashboard", 
                    style={"margin": "0", "fontWeight": "700", "fontSize": "28px"}),
            html.P("2000–2021 • Professional Analytics View", 
                   style={"margin": "5px 0 0 0", "color": "#a0aec0", "fontSize": "14px"})
        ], style={"textAlign": "center", "marginBottom": "30px"}),
        
        # KPI Cards Row
        html.Div([
            # Total Population Card
            html.Div([
                html.Div([
                    html.Div([
                        html.P("TOTAL POPULATION", className="kpi-title"),
                        html.H2(id="kpi_population", className="kpi-value"),
                        html.Div(id="kpi_population_change", className="kpi-change")
                    ], style={"flex": "1"}),
                    html.Div([
                        dcc.Graph(
                            id="population_trend_mini",
                            config={"staticPlot": True, "displayModeBar": False},
                            style={"height": "40px", "width": "100px"}
                        )
                    ], style={"marginLeft": "10px"})
                ], style={"display": "flex", "alignItems": "center", "justifyContent": "space-between"})
            ], className="kpi-card"),
            
            # Average Unemployment Rate Card
            html.Div([
                html.Div([
                    html.Div([
                        html.P("AVERAGE UNEMPLOYMENT RATE", className="kpi-title"),
                        html.H2(id="kpi_unemployment", className="kpi-value"),
                        html.Div(id="kpi_unemployment_change", className="kpi-change")
                    ], style={"flex": "1"}),
                    html.Div([
                        dcc.Graph(
                            id="unemployment_trend_mini",
                            config={"staticPlot": True, "displayModeBar": False},
                            style={"height": "40px", "width": "100px"}
                        )
                    ], style={"marginLeft": "10px"})
                ], style={"display": "flex", "alignItems": "center", "justifyContent": "space-between"})
            ], className="kpi-card"),
            
            # Selected Year Range Card
            html.Div([
                html.Div([
                    html.Div([
                        html.P("SELECTED YEAR RANGE", className="kpi-title"),
                        html.H2(id="kpi_years", className="kpi-value"),
                        html.P("Drag slider to adjust", style={"margin": "0", "fontSize": "12px", "color": "#a0aec0"})
                    ])
                ], style={"textAlign": "center"})
            ], className="kpi-card"),
        ], className="kpi-row"),
        
        # Year range slider
        html.Div([
            html.Div([
                html.Label("Select Year Range:", className="slider-label"),
                dcc.RangeSlider(
                    id="year_range",
                    min=df["Year"].min(),
                    max=df["Year"].max(),
                    step=1,
                    value=[df["Year"].min(), df["Year"].max()],
                    marks={y: str(y) for y in range(df["Year"].min(), df["Year"].max()+1, 2)},
                    tooltip={"placement": "bottom", "always_visible": False}
                )
            ], className="slider-container")
        ], style={"margin": "30px 0"}),
        
        # Charts Grid
        html.Div([
            # Unemployment Line Chart
            html.Div([
                html.Div([
                    html.H3("Unemployment Rate Trend", className="chart-title"),
                    dcc.Graph(
                        id="unemployment_line",
                        config={"displayModeBar": True, "displaylogo": False},
                        style={"height": "300px"}
                    )
                ], className="chart-card")
            ], className="chart-grid-item"),
            
            # Population Line Chart
            html.Div([
                html.Div([
                    html.H3("Population Growth", className="chart-title"),
                    dcc.Graph(
                        id="population_line",
                        config={"displayModeBar": True, "displaylogo": False},
                        style={"height": "300px"}
                    )
                ], className="chart-card")
            ], className="chart-grid-item"),
            
            # Scatter Plot
            html.Div([
                html.Div([
                    html.H3("Population vs Unemployment Rate", className="chart-title"),
                    dcc.Graph(
                        id="scatter_plot",
                        config={"displayModeBar": True, "displaylogo": False},
                        style={"height": "300px"}
                    )
                ], className="chart-card")
            ], className="chart-grid-item"),
            
            # Bar Chart
            html.Div([
                html.Div([
                    html.H3("Unemployment by Year", className="chart-title"),
                    dcc.Graph(
                        id="pivot_bar",
                        config={"displayModeBar": True, "displaylogo": False},
                        style={"height": "300px"}
                    )
                ], className="chart-card")
            ], className="chart-grid-item")
        ], className="charts-grid"),
        
        # Insights Panel
        html.Div([
            html.Div([
                html.H3("Key Insights", style={"marginTop": "0", "borderBottom": "1px solid #2d3748", "paddingBottom": "10px"}),
                html.Div(id="insights_panel", className="insights-container")
            ], className="chart-card")
        ], style={"marginTop": "30px", "maxWidth": "1200px", "margin": "0 auto"})
    ])
])

# CSS Styles
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>Professional Dashboard</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                margin: 0;
                padding: 0;
            }
            
            .kpi-row {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 20px;
                max-width: 1200px;
                margin: 0 auto 30px auto;
            }
            
            .kpi-card {
                background-color: #16223d;
                border-radius: 12px;
                padding: 20px;
                box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.2);
                transition: transform 0.2s ease;
            }
            
            .kpi-card:hover {
                transform: translateY(-5px);
            }
            
            .kpi-title {
                font-size: 12px;
                font-weight: 600;
                text-transform: uppercase;
                color: #a0aec0;
                margin: 0 0 8px 0;
                letter-spacing: 0.5px;
            }
            
            .kpi-value {
                font-size: 28px;
                font-weight: 700;
                margin: 0 0 8px 0;
                color: #ffffff;
            }
            
            .kpi-change {
                font-size: 14px;
                font-weight: 600;
            }
            
            .positive-change {
                color: #2ecc71;
            }
            
            .negative-change {
                color: #e74c3c;
            }
            
            .slider-container {
                background-color: #16223d;
                border-radius: 12px;
                padding: 20px;
                max-width: 1200px;
                margin: 0 auto;
                box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.2);
            }
            
            .slider-label {
                font-weight: 600;
                margin-bottom: 15px;
                display: block;
                color: #a0aec0;
            }
            
            .charts-grid {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 20px;
                max-width: 1200px;
                margin: 0 auto;
            }
            
            .chart-grid-item {
                min-width: 0; /* Important for responsive grid */
            }
            
            .chart-card {
                background-color: #16223d;
                border-radius: 12px;
                padding: 20px;
                height: 100%;
                box-shadow: 0 4px 20px 0 rgba(0, 0, 0, 0.2);
            }
            
            .chart-title {
                font-size: 16px;
                font-weight: 600;
                margin: 0 0 15px 0;
                color: #ffffff;
            }
            
            .insights-container {
                display: grid;
                grid-template-columns: repeat(2, 1fr);
                gap: 15px;
            }
            
            .insight-item {
                background-color: #1c2e4a;
                border-radius: 8px;
                padding: 15px;
                display: flex;
                align-items: center;
            }
            
            .insight-icon {
                font-size: 24px;
                margin-right: 15px;
                flex-shrink: 0;
            }
            
            .insight-content {
                flex: 1;
            }
            
            .insight-title {
                font-size: 14px;
                font-weight: 600;
                margin: 0 0 5px 0;
                color: #a0aec0;
            }
            
            .insight-value {
                font-size: 18px;
                font-weight: 700;
                margin: 0;
                color: #ffffff;
            }
            
            /* Range slider styling */
            .rc-slider-track {
                background-color: #3182ce;
            }
            
            .rc-slider-handle {
                border: solid 2px #3182ce;
                background-color: #16223d;
            }
            
            .rc-slider-dot-active { 
                border-color: #3182ce; 
            }
            
            /* Make charts responsive but with fixed height */
            .js-plotly-plot .plotly {
                height: 300px !important;
            }
            
            /* Responsive design for smaller screens */
            @media (max-width: 1000px) {
                .kpi-row {
                    grid-template-columns: 1fr;
                }
                
                .charts-grid {
                    grid-template-columns: 1fr;
                }
                
                .insights-container {
                    grid-template-columns: 1fr;
                }
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# Callbacks
@app.callback(
    [Output("kpi_population", "children"),
     Output("kpi_unemployment", "children"),
     Output("kpi_years", "children"),
     Output("kpi_population_change", "children"),
     Output("kpi_population_change", "className"),
     Output("kpi_unemployment_change", "children"),
     Output("kpi_unemployment_change", "className"),
     Output("unemployment_line", "figure"),
     Output("population_line", "figure"),
     Output("scatter_plot", "figure"),
     Output("pivot_bar", "figure"),
     Output("population_trend_mini", "figure"),
     Output("unemployment_trend_mini", "figure"),
     Output("insights_panel", "children")],
    [Input("year_range", "value")]
)
def update_dashboard(year_range):
    lo, hi = year_range
    dff = df[(df["Year"] >= lo) & (df["Year"] <= hi)]
    full_range_df = df[(df["Year"] >= df["Year"].min()) & (df["Year"] <= df["Year"].max())]
    
    # Calculate KPIs
    kpi_population = f"{dff['Population'].sum()/1e6:.2f}M"
    kpi_unemployment = f"{dff['UnemploymentRate'].mean():.2f}%"
    kpi_years = f"{lo} - {hi}"
    
    # Calculate changes compared to previous period
    prev_dff = df[(df["Year"] >= lo-5) & (df["Year"] <= lo-1)]
    
    if len(prev_dff) > 0:
        prev_population = prev_dff['Population'].sum()
        pop_change = ((dff['Population'].sum() - prev_population) / prev_population) * 100
        pop_change_text = f"{pop_change:+.2f}%"
        pop_change_class = "kpi-change positive-change" if pop_change >= 0 else "kpi-change negative-change"
        
        prev_unemployment = prev_dff['UnemploymentRate'].mean()
        unemp_change = dff['UnemploymentRate'].mean() - prev_unemployment
        unemp_change_text = f"{unemp_change:+.2f}%"
        unemp_change_class = "kpi-change positive-change" if unemp_change <= 0 else "kpi-change negative-change"
    else:
        pop_change_text = "N/A"
        pop_change_class = "kpi-change"
        unemp_change_text = "N/A"
        unemp_change_class = "kpi-change"
    
    # Create mini trend charts for KPIs
    pop_mini_fig = go.Figure(go.Scatter(
        x=full_range_df["Year"], 
        y=full_range_df["Population"]/1e6,
        mode='lines',
        line=dict(color=POSITIVE_COLOR, width=2),
        fill='tozeroy',
        fillcolor='rgba(46, 204, 113, 0.2)'
    ))
    pop_mini_fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False, showgrid=False),
        yaxis=dict(visible=False, showgrid=False),
        height=40,
        width=100
    )
    
    unemp_mini_fig = go.Figure(go.Scatter(
        x=full_range_df["Year"], 
        y=full_range_df["UnemploymentRate"],
        mode='lines',
        line=dict(color=NEGATIVE_COLOR, width=2),
        fill='tozeroy',
        fillcolor='rgba(231, 76, 60, 0.2)'
    ))
    unemp_mini_fig.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        margin=dict(l=0, r=0, t=0, b=0),
        xaxis=dict(visible=False, showgrid=False),
        yaxis=dict(visible=False, showgrid=False),
        height=40,
        width=100
    )
    
    # Line charts
    fig1 = px.line(dff, x="Year", y="UnemploymentRate", markers=True)
    fig2 = px.line(dff, x="Year", y="Population_millions")
    
    # Scatter chart
    fig3 = px.scatter(dff, x="Population_millions", y="UnemploymentRate",
                      size="Population", color="Year",
                      hover_name="Year",
                      color_continuous_scale=px.colors.sequential.Viridis)
    
    # Bar chart
    pivot_data = dff.groupby("Year")["UnemploymentRate"].mean().reset_index()
    fig4 = px.bar(pivot_data, x="Year", y="UnemploymentRate")
    
    # Apply dark theme & styling to all charts
    for fig in [fig1, fig2, fig3, fig4]:
        fig.update_layout(
            plot_bgcolor=CARD_BACKGROUND,
            paper_bgcolor=CARD_BACKGROUND,
            font_color=TEXT_COLOR,
            title_font_size=16,
            title_x=0.5,
            xaxis=dict(showgrid=False, color=TEXT_COLOR, linecolor=GRID_COLOR),
            yaxis=dict(showgrid=False, color=TEXT_COLOR, linecolor=GRID_COLOR),
            hovermode="x unified",
            margin=dict(l=10, r=10, t=40, b=10),
            height=300
        )
        fig.update_xaxes(showline=True, linewidth=1, linecolor=GRID_COLOR)
        fig.update_yaxes(showline=True, linewidth=1, linecolor=GRID_COLOR)
    
    # Customize individual charts
    fig1.update_traces(
        line=dict(color=NEGATIVE_COLOR, width=3), 
        marker=dict(size=8, color=NEGATIVE_COLOR)
    )
    fig1.update_layout(title_text="Unemployment Rate (%)")
    
    fig2.update_traces(
        line=dict(color=POSITIVE_COLOR, width=3), 
        marker=dict(size=8, color=POSITIVE_COLOR)
    )
    fig2.update_layout(title_text="Population (Millions)")
    
    fig3.update_traces(
        marker=dict(opacity=0.8, line=dict(width=1, color=GRID_COLOR))
    )
    fig3.update_layout(
        xaxis_title="Population (Millions)",
        yaxis_title="Unemployment Rate (%)"
    )
    
    fig4.update_traces(
        marker_color=ACCENT_COLOR
    )
    fig4.update_layout(
        yaxis_title="Unemployment Rate (%)"
    )
    
    # Generate insights
    insights = generate_insights(dff, df, lo, hi)
    
    return (kpi_population, kpi_unemployment, kpi_years, 
            pop_change_text, pop_change_class,
            unemp_change_text, unemp_change_class,
            fig1, fig2, fig3, fig4, 
            pop_mini_fig, unemp_mini_fig, insights)

def generate_insights(dff, full_df, lo, hi):
    # Calculate various insights
    insights = []
    
    # Highest unemployment year
    max_unemp = dff.loc[dff['UnemploymentRate'].idxmax()]
    insights.append({
        'icon': 'fa-chart-line',
        'title': 'Highest Unemployment',
        'value': f'{max_unemp["Year"]}: {max_unemp["UnemploymentRate"]:.1f}%',
        'color': NEGATIVE_COLOR
    })
    
    # Lowest unemployment year
    min_unemp = dff.loc[dff['UnemploymentRate'].idxmin()]
    insights.append({
        'icon': 'fa-chart-line',
        'title': 'Lowest Unemployment',
        'value': f'{min_unemp["Year"]}: {min_unemp["UnemploymentRate"]:.1f}%',
        'color': POSITIVE_COLOR
    })
    
    # Population growth
    if len(dff) > 1:
        pop_growth = ((dff['Population'].iloc[-1] - dff['Population'].iloc[0]) / dff['Population'].iloc[0]) * 100
        insights.append({
            'icon': 'fa-users',
            'title': 'Population Growth',
            'value': f'{pop_growth:+.2f}%',
            'color': POSITIVE_COLOR if pop_growth >= 0 else NEGATIVE_COLOR
        })
    else:
        insights.append({
            'icon': 'fa-users',
            'title': 'Population Growth',
            'value': 'N/A',
            'color': NEUTRAL_COLOR
        })
    
    # Average unemployment compared to historical
    historical_avg = full_df['UnemploymentRate'].mean()
    current_avg = dff['UnemploymentRate'].mean()
    diff = current_avg - historical_avg
    insights.append({
        'icon': 'fa-balance-scale',
        'title': 'Vs Historical Average',
        'value': f'{diff:+.2f}%',
        'color': POSITIVE_COLOR if diff <= 0 else NEGATIVE_COLOR
    })
    
    # Create HTML for insights
    insight_items = []
    for insight in insights:
        insight_items.append(
            html.Div([
                html.Div([
                    html.I(className=f"{insight['icon']} fa-lg", style={"color": insight['color']})
                ], className="insight-icon"),
                html.Div([
                    html.P(insight['title'], className="insight-title"),
                    html.P(insight['value'], className="insight-value", style={"color": insight['color']})
                ], className="insight-content")
            ], className="insight-item")
        )
    
    return insight_items

if __name__ == "__main__":
    app.run(debug=True)