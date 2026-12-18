#!/usr/bin/env python

# Plot output from JoSIM using the plotly package
# Example call from a Python program:
#   plotscript = /<path>/josim-plot2.py
#   josim_output_file = /<path>/<name>.csv  # or .dat
#   output = subprocess.run([plotscript, josim_output_file, "-t", "combined", "-c", "light", "-j", "2pi", "-w", caption], capture_output=False, text=False)
# Note: Arguments must be provided separately, not as a combined string.

# Import relevant packages
import os, math, sys, argparse
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import plotly

# Main function
def main():
  # Version info
  vers = "JoSIM Trace Plotting Script - 1.3 - CSV/DAT plotting script"

  # Initiate the parser
  parser = argparse.ArgumentParser(description=vers)

  # Add possible parser arguments
  parser.add_argument("input", help="the CSV input file")
  parser.add_argument("-o", "--output", help="the output file name with supported extensions: png, jpeg, webp, svg, eps, pdf")
  parser.add_argument("-d", "--dimensions", help="the dimensions of the output file")
  parser.add_argument("-x", "--html", help="save the output as an html file for later viewing")
  parser.add_argument("-t", "--type", help="type of plot: grid, stacked, combined, square, sep_comb. Default: grid", default="grid")
  parser.add_argument("-s", "--subset", nargs='+', help="subset of traces to plot. specify list of column names (as shown in csv file header), ie. \"V(1)\" \"V(2)\". Default: None")
  parser.add_argument("-c", "--color", help="set the output plot color scheme to one of the following: light, dark, presentation. Default: dark", default='dark')
  parser.add_argument("-w", "--title", help="set plot title to the provided string")
  parser.add_argument("-V", "--version", action='version', help="show script version", version=vers)
  parser.add_argument("-j", "--jump", help="plot in phase jump units: 0.5pi, pi, 2pi", default="rad")

  # Read arguments from the command line
  parser.add_argument("--source-events", help="Stacked CSV: source event table, shared ps axis and mV/µA display")
  parser.add_argument("--time-start-ps", type=float, help="First included source time, ps")
  parser.add_argument("--time-end-ps", type=float, help="Exclusive time limit, ps")
  parser.add_argument("--share-plotly", action="store_true", help="Keep plotly.min.js next to offline HTML")
  parser.add_argument("--y-range", type=float, nargs=2, metavar=("MIN", "MAX"),
                      help="Common stacked y limits in displayed units")
  args = parser.parse_args()
  if args.y_range is not None:
    lo, hi = args.y_range
    if args.type != "stacked" or not (math.isfinite(lo) and math.isfinite(hi) and lo < hi):
      parser.error("--y-range requires stacked layout and finite MIN < MAX")
  if args.time_start_ps is not None or args.time_end_ps is not None:
    if not args.source_events or not args.input.lower().endswith(".csv"):
      parser.error("Window export requires --source-events and CSV input")
    if not all(x is not None and math.isfinite(x) for x in (args.time_start_ps, args.time_end_ps)) or not 0 <= args.time_start_ps < args.time_end_ps:
      parser.error("Specify a finite range 0 <= start < end in ps")
  if args.source_events and (args.type != "stacked" or not args.subset):
    parser.error("--source-events requires -t stacked and -s")

  # List of possible output formats
  outformats = [".png", ".jpeg", ".webp", ".svg", ".eps", ".pdf"]

  # How to handle column seperation. CSV uses comma, DAT uses space.
  if (os.path.splitext(args.input)[1].lower() == ".csv"):
    if args.source_events:
      df = pd.read_csv(args.input, usecols=["time", *args.subset], float_precision="round_trip")
      if df.columns[0] != "time":
        parser.error("Expected time in first column")
      if args.time_start_ps is not None:
        # Round only the comparison key to avoid binary errors at exact boundaries.
        ps = (df["time"] * 1e12).round(9)
        df = df[(ps >= args.time_start_ps) & (ps < args.time_end_ps)]
        if df.empty:
          parser.error("No samples in requested time window")
    else:
      df = pd.read_csv(args.input, sep=',')
  elif (os.path.splitext(args.input)[1].lower() == ".dat"):
    df = pd.read_csv(args.input, delim_whitespace=True)
  else:
    print("Invalid input file specified: " + args.input)
    print("Please provide either .csv (comma seperated) or .dat (space seperated) file")
    sys.exit()

  # Determine the plot layout.
  if(args.type == "grid"):
    fig = grid_layout(df, args)
  elif(args.type == "stacked"):
    fig = stacked_layout(df, args)
  elif(args.type == "combined"):
    fig = combined_layout(df, args)
  elif(args.type == "square"):
    fig = square_layout(df, args)
  elif(args.type == "sep_comb"):
    fig = seperate_combined_layout(df, args)  
  else:
    print("Invalid plot type specified: " + args.type)
    print("Allowed plot type codes: grid, stacked, combined, square, sep_comb")
    sys.exit()
    
  # Determine the theme to plot with.
  if(args.color == 'light'):
    template = 'plotly_white'
  elif(args.color == 'dark'):
    template = 'plotly_dark'
  elif(args.color == 'presentation'):
    template = 'presentation'
  else:
    print("Invalid plot color specified: " + args.color)
    print("Please provide either light, dark or presentation as color theme")
    sys.exit()
    
  # Set the title of the plot
  if(args.title == None):
    title=os.path.splitext(os.path.basename(args.input))[0]
  else:
    title=args.title

  # Update the layout based on the settings
  fig.update_layout(
    title_text=title,
    title_font_size=30,
    template=template
  )

  # Set the mode bar buttons
  config = dict({
    'scrollZoom': True,
    'displaylogo': False,
    'toImageButtonOptions': {
        'format': 'svg',
        'filename': title,
        'height': None,
        'width': None
    },
    'modeBarButtonsToAdd': [
        'toggleSpikelines',
        'hovercompare',
        'v1hovermode'
    ]
  })

  # Determine wether to show the plot or just dump to file
  if(args.output == None and args.html == None):
    fig.show(config=config)
  elif(args.html != None and args.output == None):
    fig.write_html(args.html, include_plotlyjs="directory" if args.share_plotly else True,
                   config=config if args.source_events else None)
  elif(args.html == None and os.path.splitext(args.output)[1] in outformats):
    w, h = args.dimensions.split("x")
    fig.write_image(args.output, width=w, height=h)
  else:
    print("Unknown file format for output file specified.")
    print("Please use: png, jpeg, webp, svg, eps or pdf")  

# Function to provide the appropriate Y-axis title
def y_axis_title(figLabel, args):
  if figLabel[0] == 'V':
    return "Voltage (V)"
  elif figLabel[0] == 'I':
    return "Current (I)"
  elif figLabel[0] == 'P':
    # Phase or phase jumps
    if args.jump == 'rad':
      y_label_P = "Phase (rad)"
    elif args.jump == '0.5pi':
      y_label_P = "Phase jumps (rad/0.5pi)"
    elif args.jump == 'pi':
      y_label_P = "Phase jumps (rad/pi)"
    elif args.jump == '2pi':
      y_label_P = "Phase (turns) [rad/2pi]"
    else:
      y_label_P = "Phase (rad)"
    return y_label_P
  else:
    return "Unknown"

# Function: Phase factor to plot phase or phase jumps
def pfact(jump):
  if jump == 'rad':
    return 1.0
  elif jump == '0.5pi':
    return 1/(0.5*np.pi)
  elif jump == 'pi':
    return 1/(1.0*np.pi)
  elif jump == '2pi':
    return 1/(2.0*np.pi)
  else:
    return 1.0
  
# Return a grid of plots
def grid_layout(df, args):
  plots = df.columns[1:].tolist() if args.subset == None else args.subset
  fig = make_subplots(
    rows=math.ceil(len(plots)/2), 
    cols= 2 if len(plots) > 1 else 1,
    subplot_titles=plots,
    horizontal_spacing=0.075,
    vertical_spacing=0.2/math.ceil(len(plots)/2),
    x_title= 'Time (seconds)')
  # Add the traces
  for i in range(0, len(plots)):
    col = 1 if (i%2 == 0) else 2
    row = int(math.floor(i / 2)) + 1
    fig.add_trace(go.Scatter(
      x=df.iloc[:,0],
      y=(df.loc[:,plots[i]]*pfact(args.jump) if plots[i][0] == 'P' else df.loc[:,plots[i]]),
      mode='lines',
      name=plots[i]),
      row=row,
      col=col
    )
    fig.layout.annotations[i].x = 0.45 if (i%2 == 0) else 0.985
    if i == 0:
      fig['layout']['yaxis']['title']=y_axis_title(plots[i], args)
    else:
      fig['layout']['yaxis' + str(i+1)]['title']=y_axis_title(plots[i], args)
  return fig

# Return a square of plots
def square_layout(df, args):
  plots = df.columns[1:].tolist() if args.subset == None else args.subset
  square = math.sqrt(len(plots))
  row = int(round(square))
  col = int(math.ceil(square))
  fig = make_subplots(
    rows=row, 
    cols=col,
    subplot_titles=plots,
    horizontal_spacing=(0.25/row),
    vertical_spacing=(0.25/col),
    x_title= 'Time (seconds)')
  row_counter = 1
  col_counter = 1
  # Add the traces
  for i in range(0, len(plots)):
    if(i >= row_counter * math.ceil(square)):
      row_counter += 1
      col_counter = 1
    col = col_counter
    row = row_counter
    fig.add_trace(go.Scatter(
      x=df.iloc[:,0],
      y=(df.loc[:,plots[i]]*pfact(args.jump) if plots[i][0] == 'P' else df.loc[:,plots[i]]),
      mode='lines',
      name=plots[i]),
      row=row,
      col=col
    )
    an_pos = 1 / math.ceil(square)
    fig.layout.annotations[i].x = an_pos * col_counter - 0.5 * an_pos
    fig.update_yaxes(row=row_counter, col=col_counter, title_standoff=0, ticks="")
    fig.update_layout()
    if i == 0:
      fig['layout']['yaxis']['title']=y_axis_title(plots[i], args)
    else:
      fig['layout']['yaxis' + str(i+1)]['title']=y_axis_title(plots[i], args)
    col_counter += 1
  return fig

def mark_source_events(fig, path, start=None, end=None):
  import csv
  colors = {"COUNT": "#ffca62", "PLANE_COUNT": "#ffca62",
            "READ": "#59ccff", "READ_T1": "#59ccff", "SHIFT": "#e596ff",
            "DONE": "#71e3ac", "SAMPLE": "#ff8b81"}
  shapes = []
  with open(path, newline="") as src:
    for event in csv.DictReader(src):
      op = event["operation"]
      x = float(event.get("source_start_ps") or event["start_ps"])
      if start is not None and not start <= x < end:
        continue
      role = event["role"]
      if role == "result":
        slot = f"F{event['frame']} b{event['bit_B9_to_B0']}"
      else:
        slot = {"long_carry_test": "carry test", "arithmetic_overflow_test": "overflow test",
                "count_frame_1": "load F1", "count_frame_2": "load F2"}.get(role, role)
      if event.get("entry"):
        slot = f"{event['entry']} {slot}"
      if event.get("sample_id"):
        slot = f"S{event['sample_id']} · {role}" if op == "PLANE_COUNT" else f"S{event['sample_id']}"
      shapes.append(dict(type="line", xref="x", yref="paper", x0=x, x1=x, y0=0, y1=1,
                         line=dict(color=colors[op], width=1, dash="dot"), opacity=0.45))
      fig.add_annotation(xref="x", yref="paper", x=x, y=1, yshift=22, yanchor="bottom",
                         showarrow=False, textangle=-90, font=dict(size=11, color=colors[op]),
                         text=f"{op} · {slot}", hovertext=f"Source trigger {x:g} ps")
  # Long vertical trigger labels need space below the title on full-length plots.
  extra = 65 if any(len(a.text) >= 21 and a.textangle == -90 for a in fig.layout.annotations) else 0
  fig.update_layout(shapes=shapes, margin=dict(t=245 + extra), height=fig.layout.height + extra,
                    title=dict(y=0.977, yanchor="top"))


def stacked_layout(df, args):
  plots = df.columns[1:].tolist() if args.subset == None else args.subset
  events = getattr(args, "source_events", None)
  fig = make_subplots(
    shared_xaxes=bool(events),
    rows=len(plots), 
    cols=1,
    subplot_titles=plots,
    vertical_spacing=0.2/math.ceil(len(plots)/2),
    x_title='Time (ps)' if events else 'Time (seconds)')
  # Use the same classic SVG traces and legend with or without event markers.
  x = df.iloc[:, 0]
  if events:
    x = x * 1e12
  for i, name in enumerate(plots):
    y = df[name]
    unit = y_axis_title(name, args)
    if name.startswith("P"):
      y = y * pfact(args.jump)
    elif events and name.startswith("I"):
      y, unit = y * 1e6, "Current (µA)"
    elif events and name.startswith("V"):
      y, unit = y * 1e3, "Voltage (mV)"
    fig.add_trace(go.Scatter(x=x, y=y, mode="lines", name=name), row=i + 1, col=1)
    fig.layout.annotations[i].x = 0.985
    if events:
      fig.layout.annotations[i].xanchor = "right"
    fig.update_yaxes(title_text=unit, row=i + 1, col=1)
  fig.update_layout(height=max(650, 160 * len(plots) + (265 if events else 120)))
  if getattr(args, "y_range", None) is not None:
    fig.update_yaxes(range=args.y_range, autorange=False)
  if events:
    mark_source_events(fig, events, getattr(args, "time_start_ps", None),
                       getattr(args, "time_end_ps", None))
  return fig

# Seperate and Combine like plots
def seperate_combined_layout(df, args):
  plots = df.columns[1:].tolist() if args.subset == None else args.subset
  V = []
  P = []
  I = []
  U = []
  for i in range(0, len(plots)):
    if plots[i][0] == 'V':
        V.append(i)
    elif plots[i][0] == 'I':
        I.append(i)
    elif plots[i][0] == 'P':
        P.append(i)
    else:
        U.append(i)
  fig_count = 0
  if len(V) != 0:
      fig_count = fig_count + 1
  if len(P) != 0:
      fig_count = fig_count + 1
  if len(I) != 0:
      fig_count = fig_count + 1
  if len(U) != 0:
      fig_count = fig_count + 1 
  fig = make_subplots(
    rows=fig_count, 
    cols=1,
    vertical_spacing=0.2/math.ceil(fig_count/2),
    x_title= 'Time (seconds)')  
  # Add the traces
  fig_count = 0
  if len(U) != 0:
    fig_count = fig_count + 1
    for i in U:
        fig.add_trace(go.Scatter(
            x=df.iloc[:,0], y=df.loc[:,plots[i]],
            mode='lines',
            name=plots[i]),
            row=fig_count,
            col=1
        )
    fig['layout']['yaxis' + str(fig_count)]['title']=y_axis_title(plots[i], args)
  if len(V) != 0:
    fig_count = fig_count + 1
    for i in V:
        fig.add_trace(go.Scatter(
          x=df.iloc[:,0], y=df.loc[:,plots[i]],
          mode='lines',
          name=plots[i]),
          row=fig_count,
          col=1
        )
    fig['layout']['yaxis' + str(fig_count)]['title']=y_axis_title(plots[i], args)
  if len(P) != 0:
    fig_count = fig_count + 1
    for i in P:
        fig.add_trace(go.Scatter(
          x=df.iloc[:,0], y=df.loc[:,plots[i]]*pfact(args.jump),
          mode='lines',
          name=plots[i]),
          row=fig_count,
          col=1
        )
    fig['layout']['yaxis' + str(fig_count)]['title']=y_axis_title(plots[i], args)
  if len(I) != 0:
    fig_count = fig_count + 1
    for i in I:
        fig.add_trace(go.Scatter(
          x=df.iloc[:,0], y=df.loc[:,plots[i]],
          mode='lines',
          name=plots[i]),
          row=fig_count,
          col=1
        )
    fig['layout']['yaxis' + str(fig_count)]['title']=y_axis_title(plots[i], args)
  return fig

# Combine all the plots
def combined_layout(df, args):
  plots = df.columns[1:].tolist() if args.subset == None else args.subset
  fig = go.Figure()

  fig['layout']['xaxis']['title']= 'Time (seconds)'
  # Y-axis label for combined plot
  count_V = 0
  count_P = 0
  count_I = 0
  count_U = 0
  y_title = ""
  for i in range(0, len(plots)):
    add_title = ""
    if plots[i][0] == 'V':
        if count_V == 0:
          add_title = y_axis_title(plots[i], args)          
          count_V = count_V + 1
    elif plots[i][0] == 'I':
        if count_I == 0:
          add_title = y_axis_title(plots[i], args)
          count_I = count_I + 1
    elif plots[i][0] == 'P':
        if count_P == 0:
          add_title = y_axis_title(plots[i], args)
          count_P = count_P + 1
    else:
        if count_U == 0:
          add_title = y_axis_title(plots[i], args)
          count_U = count_U + 1
    if len(add_title) > 0:
      if len(y_title) == 0:
        y_title = add_title
      else:
        y_title = y_title + " ; " + add_title
  fig['layout']['yaxis']['title']=y_title

  # Add the traces
  for i in range(0, len(plots)):
    if plots[i][0] == 'P':
      fig.add_trace(go.Scatter(
        # Use phase factor: pfact(args.jump)
        x=df.iloc[:,0], y=df.loc[:,plots[i]]*pfact(args.jump),
        mode='lines',
        name=plots[i])
      )
    else:
      fig.add_trace(go.Scatter(
        x=df.iloc[:,0], y=df.loc[:,plots[i]],
        mode='lines',
        name=plots[i])
      )
  return fig

if __name__ == '__main__':
  main()
