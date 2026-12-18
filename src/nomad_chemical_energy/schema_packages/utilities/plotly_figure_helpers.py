import plotly.graph_objs as go


def _side_legend(fig, x=1.02):
    """
    Legend at the right side of the plot. Clicking an entry shows/hides its trace,
    double clicking isolates it. Left alone for plots with fewer than two traces.
    `x` can be raised for plots that have a second y axis on the right.
    """
    if len(fig.data) > 1:
        fig.update_layout(
            showlegend=True,
            legend={
                'orientation': 'v',
                'x': x,
                'xanchor': 'left',
                'y': 1,
                'yanchor': 'top',
            },
        )
    return fig


def make_current_density_over_voltage_rhe_cv_plot(cycles):
    fig = go.Figure().update_layout(title_text='Current Density over Voltage RHE')
    if not cycles or cycles is None:
        return fig
    v_unit = None
    cd_unit = None
    for idx, cycle in enumerate(cycles):
        if cycle.voltage_rhe_compensated is None or cycle.current_density is None:
            continue
        if v_unit is None or cd_unit is None:
            v_unit = f'{cycle.voltage_rhe_compensated.units:~P}'
            cd_unit = f'{cycle.current_density.units:~P}'
        fig.add_trace(
            go.Scatter(
                name=f'Current Density {idx}',
                x=cycle.voltage_rhe_compensated,
                y=cycle.current_density,
                mode='lines',
                hoverinfo='x+y+name',
            )
        )
    fig.update_layout(
        showlegend=True,
        xaxis={
            'fixedrange': False,
            'title': f'Voltage RHE compensated ({v_unit})',
        },
        yaxis={
            'fixedrange': False,
            'title': f'Current Density ({cd_unit})',
        },
        hovermode='x unified',
    )
    return _side_legend(fig)
