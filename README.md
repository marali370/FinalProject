# FinalProject
Soil Profile - Final Project 

Prompt AI:
Develop a python code that creates an application to visualize a soil profile and plot
an effective stress profile with embedded matplotlib plotting using pyQt6, matplotlib,
and numpy packages. To the left of the soil profile I would like there to be an area
where the inputs for each layer can be added. This model should be in US units.

Widget 1: Inputs
Widget 2: Soil Profile
Widget 3: Stress Profile

Inputs:
- there should be a class SoilLayer with the soil layer properties name, unit weight,
  and thickness
- n number of soil layers - for this a textbox entry can be used to input how
  many layers there are
- the number of soil layers should then be used to create a dropdown box, with index 0
  to n-1, where you can select which layer you will be adjusting the properties for.
- toggle layers on and off with checkbox. If layer is off previous layer and latter layer
  are now next to each other.
- the properties which will be adjusted are the name, thickness (t) and unit weight of
  soil (greek symbol gamma).
- for the overall soil profile the features that will need to be adjusted are the water
  table depth and the increment at which the effective unit weight will be calculated.
  water table as slides and increment as text entry.

Calculations:
- The calculations can be put in a class StressProfile
- calculate at each increment
    - calculate total vertical stress (gamma) = sum(from the increments before) + (unit
      weight of soil * depth) * increment
    - calculate pore water pressure (u) = unit weight of water * depth of water. above
      water table pore water pressure is 0.
    - calculate effective vertical stress (gamma') = gamma - u
- calculated values should change after a calculate button is pushed

GUI:
- Inputs on the left side of plot/application area
- Soil profile in the middle
    - On each layer, in the center, display stacked on top and centered: Layer 1: {name},
      t: {thickness}, and gamma(symbol): {unit weight}
    - display each layer as a different color
    - display y-axis with depths from 0 that adjusts based on the profile depth which is
      based on the thickness of each layer.
    - water table depth on soil profile with blue dashed line
    - legend that shows t is thickness, gamma is unit weight of soil and dashed blue line
      is water table depth.
- Stress profile on the right
    - plot effective vertical stress profile as a line in red
    - plot the pore water profile as a line in blue
    - plot the total stress profile as a line in orange
    - water table depth on soil profile with blue dashed horizontal line
    - y axis in depth (ft) and x axis is vertical effective stress (psf)
- push button for calculate
- push button for export to PNG and export to PDF that export the soil profile and vertical
  stress profile as PNG and PDF respectively.
