# Sharpend's VFX Scripts

## Overview
Welcome!
This is a repo for the Python Scripts I made for FL Studio's VFX Script Plugin.
![ui_demo_screenshot.png](images/ui_demo_screenshot.png)<br>

## Quick Start
For Quick musical use in FL Studio:
1. Click on "<> Code" tab in github repo page.<br>
2. Inside the "<> Code" dropdown menu, Click on "Download ZIP".<br>
![installation_step_download_zip.png](images/installation_step_download_zip.png) <br>
3. Extract the .zip archive on your computer.<br>
![installation_step_extract_zip.png](images/installation_step_extract_zip.png) <br>
4. Inside extracted .zip archive, copy "sharpends_vfx_scripts_library" directory into FL Studio User Data Folder at:<br>
"\<FL Studio User Data Folder\>\VFX Script\Python\"<br>
Example: "C:\Users\my_user\Documents\Image-Line\VFX Script\Python\sharpends_vfx_scripts_library"<br>
See more about FL User Data Folder: https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/envsettings_files.htm#userdata <br>
FL Studio 26.1 Beta 2 (2026/04/09) 21719: VFX Script: allow importing files from \[User Data Folder\] > VFX Script > Python <br>
https://www.image-line.com/fl-studio-learning/fl-studio-online-manual/html/WhatsNew.htm <br>
![installation_step_library_dir_in_fl_data_folder.png](images/installation_step_library_dir_in_fl_data_folder.png) <br>
5. Inside extracted .zip archive, go to "Presets\VFX_Script".<br>
6. Double click on the .fst file or drag it into FL Studio inside Patcher (Generator) to load.<br>
7. Connect the MIDI Output (Green Dot) from the script to your favorite generator and start playing!<br>
![installation_step_connected_instrument_in_patcher.png](images/installation_step_connected_instrument_in_patcher.png) <br>

For Coding purposes - you can access the python code directly from Python_Scripts/ dir.<br>
Additional modules are located at sharpends_vfx_scripts_library/ dir.<br>

You can watch a breakdown of what these scripts can do on my youtube: https://youtu.be/GXzUiVu9CAM

## KeyMod
KeyMod is meant to save you the menu diving of MIDI keyboards for all your velocity & pitch needs.<br>
This script offers a quick & easy way to modify performance of sequenced notes & live playing:<br>
Pitch transpose by semitones & octaves<br>
Velocity modifiers:<br>
base offset, multiplier, min & max thresholds & randomize velocity<br>
KeyMod Walkthrough: https://youtu.be/JUcpmSgZ1pw <br>
![ui_keymod.png](images/ui_keymod.png)<br>

## Harmonizer
Harmonizer is a modular harmony voice generator, here to introduce simple & randomly generated harmony to your MIDI.<br>
It can Generate additional velocity modified harmony voices, that are quantized to scale.<br>
These voices can be a set interval, or be randomly chosen from 2 different randomization modes.<br>
Harmonizer Walkthrough: https://youtu.be/QeTsmlNEF7I <br>
![ui_harmonizer.png](images/ui_harmonizer.png)<br>

## Harp
Harp is a Crescendo-like simulation, achieved by playing fast notes that progress towards your played note.<br>
Harp can create upwards & downwards Crescendos & quantize them to scale.<br>
Crescendo time & behavior can be controlled by the Time section, and be polyphony safe for lower CPU & voice usage.<br>
Harp Walkthrough: https://youtu.be/x0T-aMf9n0k <br>
![ui_harp.png](images/ui_harp.png)<br>

## Sequencer
Sequencer is a sequence generator that expands a single note into sequenced patterns.<br>
Sequencer can work in 2 modes - Steps & Pattern mode.<br>
Steps mode automatically generates 1 step after the other, with no repeating notes in the sequence.<br>
Pattern mode uses handwritten patterns to create sequences that can have repeating notes, and breaks(silence).<br>
Sequencer Walkthrough: https://youtu.be/vOiHz_tuHOY <br>
![ui_sequencer.png](images/ui_sequencer.png)<br>
