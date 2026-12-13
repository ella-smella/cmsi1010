from math import radians
from Tree.core import Tree
from PIL import Image

background_color = (200, 240, 250)
leaf_color = (30, 160, 30)
trunk_width = 30
base_trunk_color = (50, 40, 0)
small_branch_color = (180, 130, 30)
branch_gradient = (*base_trunk_color, *small_branch_color)

trunk_length = 200
first_branch_line = (0, 0, 0, -trunk_length)
age = 10

# One entry per tree: different angles/scales give different shapes
tree_shapes = [
    [(0.75, radians(-30)), (0.75, radians(30))],
    [(0.5, radians(-30)),(0.4, radians(40))],
    [(0.75, radians(-45)), (0.65, radians(15)), (0.5, radians(2))],
    [(0.80, radians(-10)), (0.80, radians(10))],
]

#Building the following code was assisted with Claude
# Build and render each tree on its own image
images = []
for branches in tree_shapes:
    tree = Tree(pos=first_branch_line, branches=branches)
    tree.grow(age)
    tree.move_in_rectangle()
    img = Image.new("RGB", tree.get_size(), background_color)
    tree.draw_on(img, branch_gradient, leaf_color, trunk_width)
    images.append(img)

# Combine side by side, bottoms aligned so the trunks sit on the same ground line
margin = 40
total_w = sum(i.width for i in images) + margin * (len(images) + 1)
total_h = max(i.height for i in images) + 2 * margin
canvas = Image.new("RGB", (total_w, total_h), background_color)

x = margin
for img in images:
    y = total_h - margin - img.height
    canvas.paste(img, (x, y))
    x += img.width + margin

canvas.show()
