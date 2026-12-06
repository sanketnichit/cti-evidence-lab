"""Draw the two v0.2 counterexamples in Markdown, LaTeX, and ReportLab."""

from html import escape

WIDTH, HEIGHT = 430, 96
BOX_W, BOX_H = 46, 20
X = (160, 238, 316, 394)

FIGURES = {
    "occurrence-identity-loss.svg": (
        ("Occurrences", ("u: A", "v: B", "w: B", "x: C"), ((0, 1), (2, 3))),
        ("Technique projection", ("A", "B", "C"), ((0, 1), (1, 2))),
    ),
    "interpretation-pooling.svg": (
        ("Profile 1", ("u: A", "v: B", "x: C"), ((0, 1),)),
        ("Profile 2", ("u: A", "v: B", "x: C"), ((1, 2),)),
        ("Pooled graph", ("u: A", "v: B", "x: C"), ((0, 1), (1, 2))),
    ),
}


def rows(name):
    data = FIGURES[name]
    for index, (label, nodes, edges) in enumerate(data):
        y = (HEIGHT // 2 + 15 - index * 30) if len(data) == 2 else (78 - index * 30)
        yield label, y, zip(X, nodes), [(X[a] + BOX_W // 2, X[b] - BOX_W // 2) for a, b in edges]


def latex(name):
    result = [r"\setlength{\unitlength}{1pt}", rf"\begin{{picture}}({WIDTH},{HEIGHT})", r"\small"]
    for label, y, nodes, edges in rows(name):
        result.append(rf"\put(0,{y}){{\makebox(0,0)[l]{{{label}}}}}")
        for x, node in nodes:
            result.append(rf"\put({x - BOX_W // 2},{y - BOX_H // 2}){{\framebox({BOX_W},{BOX_H}){{{node}}}}}")
        for left, right in edges:
            result.append(rf"\put({left},{y}){{\vector(1,0){{{right-left}}}}}")
    return result + [r"\end{picture}"]


def svg(name):
    result = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
              f'viewBox="0 0 {WIDTH} {HEIGHT}" role="img">',
              '<g fill="#202020" stroke="#202020" font-family="sans-serif" font-size="12">']
    for label, y, nodes, edges in rows(name):
        y = HEIGHT - y
        result.append(f'<text x="1" y="{y+4}" stroke="none">{escape(label)}</text>')
        for x, node in nodes:
            result.append(f'<rect x="{x-BOX_W//2}" y="{y-BOX_H//2}" width="{BOX_W}" height="{BOX_H}" fill="white"/>')
            result.append(f'<text x="{x}" y="{y+4}" stroke="none" text-anchor="middle">{escape(node)}</text>')
        for left, right in edges:
            result.append(f'<path d="M{left} {y}H{right-2}"/>'
                          f'<path d="M{right-6} {y-3}L{right} {y}L{right-6} {y+3}Z"/>')
    return "\n".join(result + ["</g>", "</svg>", ""])


def drawing(name, font):
    from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
    from reportlab.lib.colors import black, white

    graph = Drawing(WIDTH, HEIGHT)
    for label, y, nodes, edges in rows(name):
        graph.add(String(0, y - 4, label, fontName=font, fontSize=11))
        for x, node in nodes:
            graph.add(Rect(x - BOX_W // 2, y - BOX_H // 2, BOX_W, BOX_H, fillColor=white))
            graph.add(String(x, y - 4, node, fontName=font, fontSize=11, textAnchor="middle"))
        for left, right in edges:
            graph.add(Line(left, y, right - 2, y))
            graph.add(Polygon([right - 6, y - 3, right, y, right - 6, y + 3], fillColor=black))
    return graph
