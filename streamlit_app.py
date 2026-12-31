import streamlit as st
import charts
import filters as fl
import meters

st.set_page_config(page_title="Classic Cars of the 1980s", layout="wide")


@st.cache_data
def get_data():
    return fl.clean(fl.load())


df = get_data()
num, cat, _ = fl.columns(df)
years = df.model_date.dt.year
Y0, Y1 = int(years.min()), int(years.max())
run = st.session_state.setdefault("run", 0)  # a new key resets each widget


def reset():
    st.session_state.run += 1


def pick(label, options, default, where):
    return where.selectbox(label, options, index=options.index(default),
                           format_func=charts.nice, key=f"{label}{run}")


sb = st.sidebar
sb.header("Filters")
sb.button("Reset filters", on_click=reset)
fuel = sb.selectbox("Fuel type", [fl.ALL] + sorted(df.fuel_type.unique()), key=f"fuel{run}")
makes = sb.multiselect("Makes", sorted(df.make.unique()), key=f"makes{run}")
word = sb.text_input("Search", key=f"word{run}")
column = pick("Range column", num, "combined_mpg", sb)
lo, hi = float(df[column].min()), float(df[column].max())
low, high = sb.slider("Value range", lo, hi, (lo, hi), key=f"range{column}{run}")
start, end = sb.slider("Model years", Y0, Y1, (Y0, Y1), key=f"years{run}")
data = fl.apply(df, fuel, makes, column, low, high, start, end, word)

st.title("Classic Cars, 1984 to 1989")
st.write("Fuel economy, engines and emissions of US market models.")
if data.empty:
    st.warning("No cars match these filters. Press Reset filters.")
    st.stop()

html = meters.STYLE + meters.panel(data, df)
html = f'<div style="font-family:sans-serif;color:#64748b">{html}</div>'
if hasattr(st, "iframe"):
    st.iframe(html, height="content")
else:
    st.components.v1.html(html, height=330, scrolling=True)

a, b, c = st.columns(3)
group = pick("Group charts by", cat, "vehicle_class", a)
value = pick("Value to analyse", num, "combined_mpg", b)
other = pick("Scatter against", num, "engine_litres", c)

figs = charts.build(data, group, value, other)
start_at = 0
for tab, count in zip(st.tabs(["Makes and classes", "Economy", "Relationships", "Over time"]), [3, 3, 2, 2]):
    with tab:
        cols = st.columns(2)
        for i, fig in enumerate(figs[start_at:start_at + count]):
            cols[i % 2].pyplot(fig)
    start_at += count

with st.expander("View filtered data"):
    st.dataframe(data.head(300))
