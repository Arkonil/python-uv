import numpy as np
import pandas as pd

np.random.seed(42)

years = ["2023", "2024", "__TOTAL_VALUE__"]
# Make extremely long names for testing squish
quarters = [
    "Q1",
    "Q2",
    "Q3",
    "Q4",
    "__TOTAL_VALUE__",
]
months = ["M1", "M2", "M3", "__TOTAL_VALUE__"]

raw_rows = []
for y in years:
    if y == "__TOTAL_VALUE__":
        raw_rows.append((y, "__TOTAL_VALUE__", "__TOTAL_VALUE__"))
        continue
    for q in quarters:
        if q == "__TOTAL_VALUE__":
            raw_rows.append((y, q, "__TOTAL_VALUE__"))
            continue
        elif q == "":
            continue
        for m in months:
            if m == "" or m == "__TOTAL_VALUE__":
                if m == "__TOTAL_VALUE__":
                    raw_rows.append((y, q, "__TOTAL_VALUE__"))
                continue
            raw_rows.append((y, q, m))

r_index = pd.MultiIndex.from_tuples(raw_rows, names=["Year", "Quarter", "Month"])

c_index_tuples = [
    ("North America", "Vehicles", "Cars"),
    ("North America", "Vehicles", "Trucks"),
    ("North America", "Vehicles", "__TOTAL_VALUE__"),
    ("North America", "Electronics", "Phones"),
    ("North America", "Electronics", "Laptops"),
    ("North America", "Electronics", "__TOTAL_VALUE__"),
    ("North America", "__TOTAL_VALUE__", "__TOTAL_VALUE__"),
    ("EMEA", "Vehicles", "Cars"),
    ("EMEA", "Vehicles", "Trucks"),
    ("EMEA", "Vehicles", "__TOTAL_VALUE__"),
    ("EMEA", "__TOTAL_VALUE__", "__TOTAL_VALUE__"),
    ("__TOTAL_VALUE__", "__TOTAL_VALUE__", "__TOTAL_VALUE__"),
]
c_index = pd.MultiIndex.from_tuples(
    c_index_tuples, names=["Region", "Category", "Product"]
)

df = pd.DataFrame(
    np.random.randn(len(r_index), len(c_index)), index=r_index, columns=c_index
).map(lambda v: f"{v:.2f}")


def generate_pivot_html(df: pd.DataFrame, total_str: str) -> str:
    row_levels = df.index.nlevels
    col_levels = df.columns.nlevels

    # Header Corner
    header_corner_elements: list[list[str]] = [[] for _ in range(col_levels)]

    for c_l in range(col_levels):
        if c_l < col_levels - 1:
            header_corner_elements[c_l].append(
                f'<th class="spanned header-corner" colspan="{row_levels}">{df.columns.names[c_l]}</th>'
            )
        else:
            for r_l in range(row_levels):
                name = df.index.names[r_l]

                if r_l == row_levels - 1:
                    last_col_name = df.columns.names[-1]
                    name = f"{name} \\ {last_col_name}"

                header_corner_elements[c_l].append(
                    f'<th class="header-corner bottom-level">{name}</th>'
                )

    # Column Headers
    column_header_elements: list[list[str]] = [[] for _ in range(col_levels)]

    column_df = df.columns.to_frame().reset_index(drop=True).T

    for c_l in range(col_levels):
        current_val = None
        current_span = 0

        is_last_level = c_l == col_levels - 1

        for c_i in range(df.columns.size):
            val = column_df.iat[c_l, c_i]

            if val == total_str:
                if current_val is not None:
                    column_header_elements[c_l].append(
                        f'<th class="column-header {"bottom-level" if is_last_level else ""}" colspan="{current_span}">{current_val}</th>'
                    )

                current_val = None
                current_span = 0

                if c_l > 0 and column_df.iat[c_l - 1, c_i] == total_str:
                    continue

                column_header_elements[c_l].append(
                    f'<th class="column-header bottom-level" rowspan="{col_levels - c_l}">{"Grand" if c_l == 0 else column_df.iat[c_l - 1, c_i]}<br/>Total</th>'
                )
            elif val == current_val:
                current_span += 1
            elif current_val is None:
                current_val = val
                current_span = 1
            else:
                column_header_elements[c_l].append(
                    f'<th class="column-header {"bottom-level" if is_last_level else ""}" colspan="{current_span}">{current_val}</th>'
                )

                current_val = val
                current_span = 1

    # Row Indices
    row_index_elements: list[list[str]] = [[] for _ in range(df.index.size)]

    row_df = df.index.to_frame().reset_index(drop=True)

    for r_l in range(row_levels):
        current_val = None
        current_span = 0

        for r_i in range(df.index.size):
            val = row_df.iat[r_i, r_l]

            if val == total_str:
                if current_val is not None:
                    row_index_elements[r_i - current_span].append(
                        f'<th rowspan="{current_span}">{current_val}</th>'
                    )

                current_val = None
                current_span = 0

                if r_l > 0 and row_df.iat[r_i, r_l - 1] == total_str:
                    continue

                row_index_elements[r_i - current_span].append(
                    f'<th colspan="{row_levels - r_l}">{"Grand" if r_l == 0 else row_df.iat[r_i, r_l - 1] + " -"} Total</th>'
                )
            elif val == current_val:
                current_span += 1
            elif current_val is None:
                current_val = val
                current_span = 1
            else:
                row_index_elements[r_i - current_span].append(
                    f'<th rowspan="{current_span}">{current_val}</th>'
                )

                current_val = val
                current_span = 1

    # Values
    body_elements: list[list[str]] = [
        [None for _ in range(df.columns.size)] for _ in range(df.index.size)
    ]

    for r_i, (row_idx_tuple, row_series) in enumerate(df.iterrows()):
        if not isinstance(row_idx_tuple, tuple):
            row_idx_tuple = (row_idx_tuple,)

        for c_i, (col_idx_tuple, val) in enumerate(row_series.items()):
            if not isinstance(col_idx_tuple, tuple):
                col_idx_tuple = (col_idx_tuple,)

            total_count = (row_idx_tuple + col_idx_tuple).count(total_str)

            body_elements[r_i][c_i] = f"<td>{total_count} + {val}</td>"

    html: list[str] = []
    html.append('<div class="table-container">')
    html.append('<table class="pivot-table">')

    html.append("<thead>")

    for hc_cells, ch_cells in zip(header_corner_elements, column_header_elements):
        html.append("<tr>")
        html.extend(hc_cells + ch_cells)
        html.append("</tr>")

    html.append("</thead>")

    html.append("<tbody>")

    for ri_cells, tb_cells in zip(row_index_elements, body_elements):
        html.append("<tr>")
        html.extend(ri_cells + tb_cells)
        html.append("</tr>")

    html.append("</tbody>")

    html.append("</table>")
    html.append("</div>")

    table_html = "".join(html)

    return f"""
        <!DOCTYPE html>
        <html>
            <head>
                <link rel="stylesheet" href="styles.css">
                <script src="script.js" defer></script>
            </head>
            <body>
                {table_html}
            </body>
        </html>"""


HTML = generate_pivot_html(df, total_str="__TOTAL_VALUE__")

with open("index.html", "w", encoding="utf-8") as fp:
    fp.write(HTML)
