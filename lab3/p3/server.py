import turtle

def dump_gui():
    # Save the drawing as an EPS file
    ts.getcanvas().postscript(file="image.eps")

def draw_sierpinski(length, depth):
    if depth == 0:
        for i in range(3):  # Draw a triangle
            t.fd(length)
            t.left(120)
    else:
        draw_sierpinski(length / 2, depth - 1)  # Top triangle
        t.fd(length / 2)
        draw_sierpinski(length / 2, depth - 1)  # Bottom left triangle
        t.bk(length / 2)
        t.left(60)
        t.fd(length / 2)  # Move to the bottom right position
        t.right(60)
        draw_sierpinski(length / 2, depth - 1)  # Bottom right triangle
        t.left(60)
        t.bk(length / 2)
        t.right(60)

ts = turtle.Screen()
t = turtle.RawTurtle(ts)
t.speed(0)

t.penup()
t.goto(-200, -175)
t.pendown()
draw_sierpinski(400, 2)
t.hideturtle()

# Ensure the turtle graphics window is visible before saving
ts.update()  # Update the screen
dump_gui()   # Call the function to save the image

turtle.done()  # Finish the turtle graphics
