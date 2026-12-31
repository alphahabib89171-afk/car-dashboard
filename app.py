import gradio as gr
import charts
import filters as fl
import meters

df = fl.clean(fl.load())
num, cat, _ = fl.columns(df)
years = df.model_date.dt.year.dropna().astype(int)
Y0, Y1 = int(years.min()), int(years.max())
FUELS = [fl.ALL] + sorted(df.fuel_type.unique())
MAIN = "combined_mpg"


def bounds(column):
    return float(df[column].min()), float(df[column].max())


def update(fuel, makes, column, low, high, start, end, word, group, value, other):
    data = fl.apply(df, fuel, makes, column, low, high, start, end, word)
    if data.empty:
        return ["<h3>No cars match. Press Reset.</h3>"] + [None] * 10 + [data]
    cards = meters.panel(data, df)
    return [cards] + charts.build(data, group, value, other) + [data.head(300)]


with gr.Blocks(title="Classic Cars of the 1980s") as demo:
    gr.HTML(meters.STYLE + '<div class="hero"><h1>Classic Cars, 1984 to 1989</h1>'
            '<p>Fuel economy, engines and emissions of US market models.</p></div>')
    cards = gr.HTML()
    with gr.Sidebar(width=300, open=True):
        gr.Markdown("## Filters")
        reset = gr.Button("Reset filters", variant="primary")
        fuel = gr.Dropdown(FUELS, value=fl.ALL, label="Fuel type (category)")
        makes = gr.Dropdown(sorted(df.make.unique()), value=[],
                                multiselect=True, label="Makes (multi-select)")
        word = gr.Textbox(label="Search")
        column = gr.Dropdown(num, value=MAIN, label="Range column")
        low = gr.Slider(*bounds(MAIN), value=bounds(MAIN)[0], step=None, label="Minimum (drag to filter)")
        high = gr.Slider(*bounds(MAIN), value=bounds(MAIN)[1], step=None, label="Maximum (drag to filter)")
        start = gr.Slider(Y0, Y1, value=Y0, step=1, label="From year")
        end = gr.Slider(Y0, Y1, value=Y1, step=1, label="To year")
    with gr.Row():
        group = gr.Dropdown(cat, value="vehicle_class", label="Group charts by")
        value = gr.Dropdown(num, value=MAIN, label="Value to analyse")
        other = gr.Dropdown(num, value="engine_litres", label="Scatter against")
    plots = []
    for tab, count in [("Makes and classes", 3), ("Economy", 3), ("Relationships", 2), ("Over time", 2)]:
        with gr.Tab(tab), gr.Row():
            plots += [gr.Plot(min_width=420) for _ in range(count)]
    with gr.Tab("Data"):
        table = gr.Dataframe()

    inputs = [fuel, makes, column, low, high, start, end, word, group, value, other]
    outputs = [cards] + plots + [table]

    def rescale(c):
        lo, hi = bounds(c)
        return (gr.update(minimum=lo, maximum=hi, value=lo),
                gr.update(minimum=lo, maximum=hi, value=hi))

    column.input(rescale, column, [low, high]).then(update, inputs, outputs)
    for box in [fuel, makes, group, value, other]:
        box.input(update, inputs, outputs)
    for slider in [low, high, start, end]:
        slider.release(update, inputs, outputs)
    word.submit(update, inputs, outputs)

    lo0, hi0 = bounds(MAIN)
    defaults = [fl.ALL, [], MAIN, lo0, hi0, Y0, Y1, "", "vehicle_class", MAIN, "engine_litres"]
    reset.click(rescale, gr.State(MAIN), [low, high]).then(
        lambda: defaults, None, inputs).then(update, inputs, outputs)
    demo.load(update, inputs, outputs)

if __name__ == "__main__":
    demo.launch()
