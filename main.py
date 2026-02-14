from tkinter import *
from tkinter import ttk
import winsound
import globalVariables as vars
import random
import time
import asyncio

random.seed(int(time.time()))

def prompt(text):
    from tkinter import simpledialog
    return simpledialog.askstring("Input", text)

def refreshArray(newArrSize):
    vars.arraySize = newArrSize
    vars.mainArray = list(range(1, vars.arraySize + 1))
    drawArray()
		
def soundifyArrayItem(itemIndex):
	if vars.arraySize > 0 and 0 <= itemIndex < len(vars.mainArray):
		freq = int(vars.mainArray[itemIndex] / vars.arraySize * 2000 + 400)
		winsound.Beep(freq, 20)
	
def shuffleArray():
	random.shuffle(vars.mainArray)
	drawArray()

# --- DRAWING LOGIC (Anti-Flicker & Thread Safe) ---
bar_rects = []
def drawArray():
    root.after(0, _draw_internal)

def _draw_internal():
    global bar_rects
    if not vars.mainArray: return
    c_width, c_height = 600, 580
    n = len(vars.mainArray)
    bar_width = c_width / n
    max_val = max(vars.mainArray)
    
    if len(bar_rects) != n:
        canvas.delete("all")
        bar_rects.clear()
        for i in range(n):
            rect = canvas.create_rectangle(0,0,0,0, fill="royalblue", outline="white")
            bar_rects.append(rect)
    
    for i, val in enumerate(vars.mainArray):
        x0, y0 = i * bar_width, c_height - (val / max_val * c_height)
        x1, y1 = (i + 1) * bar_width, c_height
        canvas.coords(bar_rects[i], x0, y0, x1, y1)

# --- SORTING ALGORITHMS ---
def selectionSortStep(i):
	if i < vars.arraySize - 1:
		smallest = i
		for j in range(i + 1, vars.arraySize):
			if vars.mainArray[j] < vars.mainArray[smallest]:
				smallest = j
		vars.mainArray[i], vars.mainArray[smallest] = vars.mainArray[smallest], vars.mainArray[i]
		soundifyArrayItem(i)
		drawArray()
		root.after(20, lambda: selectionSortStep(i + 1))

def bubbleSortStep(i, j):
    if i < vars.arraySize:
        if j < vars.arraySize - i - 1:
            if vars.mainArray[j] > vars.mainArray[j + 1]:
                vars.mainArray[j], vars.mainArray[j + 1] = vars.mainArray[j + 1], vars.mainArray[j]
                soundifyArrayItem(j)
                drawArray()
            root.after(10, lambda: bubbleSortStep(i, j + 1))
        else:
            root.after(10, lambda: bubbleSortStep(i + 1, 0))

def insertionSortStep(i):
    if i < vars.arraySize:
        key = vars.mainArray[i]
        j = i - 1
        def insertionInner(idx, k):
            if idx >= 0 and vars.mainArray[idx] > k:
                vars.mainArray[idx + 1] = vars.mainArray[idx]
                soundifyArrayItem(idx)
                drawArray()
                root.after(10, lambda: insertionInner(idx - 1, k))
            else:
                vars.mainArray[idx + 1] = k
                drawArray()
                root.after(10, lambda: insertionSortStep(i + 1))
        insertionInner(j, key)

async def quickSort(low, high):
    if low < high:
        pivot_idx = await partition(low, high)
        await quickSort(low, pivot_idx - 1)
        await quickSort(pivot_idx + 1, high)

async def partition(low, high):
    pivot = vars.mainArray[high]
    i = low - 1
    for j in range(low, high):
        if vars.mainArray[j] < pivot:
            i += 1
            vars.mainArray[i], vars.mainArray[j] = vars.mainArray[j], vars.mainArray[i]
            # Рисуем и звучим реже, чтобы не "висло" на больших массивах
            if vars.arraySize < 50 or j % 2 == 0:
                soundifyArrayItem(i)
                drawArray()
                await asyncio.sleep(0.01)
    vars.mainArray[i + 1], vars.mainArray[high] = vars.mainArray[high], vars.mainArray[i + 1]
    drawArray()
    await asyncio.sleep(0.01)
    return i + 1

def startQuickSort():
    import threading
    threading.Thread(target=lambda: asyncio.run(quickSort(0, vars.arraySize - 1)), daemon=True).start()

# --- UI SETUP ---
root = Tk()
root.geometry("800x600")
root.title("Array Visualizer - Internet Explorer")
root.resizable(False,False)

canvas = Canvas(root, width=600, height=580, bg="white")
canvas.pack(side=LEFT, padx=10, pady=10)

buttons = ttk.Frame(root, borderwidth=1, relief=SOLID, padding=[8, 10])
buttons.pack(side=RIGHT, fill=Y, padx=5, pady=5)

ttk.Button(buttons,text="Refresh",command=lambda: refreshArray(int(prompt("Size") or 0))).pack(anchor=N) 
ttk.Button(buttons,text="Shuffle",command=shuffleArray).pack(anchor=N)
ttk.Button(buttons,text="Selection",command=lambda: selectionSortStep(0)).pack(anchor=N)
ttk.Button(buttons,text="Bubble",command=lambda: bubbleSortStep(0, 0)).pack(anchor=N)
ttk.Button(buttons,text="Insertion",command=lambda: insertionSortStep(1)).pack(anchor=N)
ttk.Button(buttons,text="Quick",command=startQuickSort).pack(anchor=N)

root.mainloop()
