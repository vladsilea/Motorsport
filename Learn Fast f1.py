import fastf1
from fastf1 import plotting
from fastf1 import utils
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
import pandas as pd
import os

# ============ CONFIG ============
year = 2025
grand_prix = 'Belgium'
session_type = 'Q'
driver1 = 'VER'
driver2 = 'LEC'
num_minisectors = 20

team_colors = {
    'Red Bull Racing': '#1E41FF',
    'Ferrari': '#DC0000',
    'Mercedes': '#00D2BE',
    'McLaren': '#FF8700',
    'Aston Martin': '#006F62',
    'Alpine': '#0090FF',
    'AlphaTauri': '#2B4562',
    'AlphaTauri RB': '#2B4562',
    'Alfa Romeo': '#900000',
    'Williams': '#005AFF',
    'Haas F1 Team': '#B6BABD',
    'Kick Sauber': '#52E252',
    'Racing Bulls': '#2B4562'
}

# ============ INIT ============
fastf1.Cache.enable_cache('cache')
mpl.style.use('dark_background')
plotting.setup_mpl(mpl=True)

session = fastf1.get_session(year, grand_prix, session_type)
session.load()

lap1 = session.laps.pick_driver(driver1).pick_fastest()
lap2 = session.laps.pick_driver(driver2).pick_fastest()
tel1 = lap1.get_car_data().add_distance()
tel2 = lap2.get_car_data().add_distance()

color1 = team_colors.get(lap1['Team'], 'blue')
color2 = team_colors.get(lap2['Team'], 'orange')

# ============ DASHBOARD TELEMETRIA ============
delta_time, ref_tel, _ = utils.delta_time(lap1, lap2)

fig, axs = plt.subplots(6, 1, figsize=(14, 18), sharex=True)

axs[0].plot(tel1['Distance'], tel1['Speed'], color=color1, label=driver1)
axs[0].plot(tel2['Distance'], tel2['Speed'], color=color2, label=driver2)
axs[0].set_ylabel("Speed [km/h]")
axs[0].set_title(f"Telemetry Comparison - {driver1} vs {driver2} ({grand_prix} {year})")
axs[0].legend()
axs[0].grid(True, linestyle='--', alpha=0.7)

axs[1].plot(tel1['Distance'], tel1['Throttle'], color=color1)
axs[1].plot(tel2['Distance'], tel2['Throttle'], color=color2)
axs[1].set_ylabel("Throttle [%]")
axs[1].grid(True, linestyle='--', alpha=0.7)

axs[2].plot(tel1['Distance'], tel1['Brake'], color=color1)
axs[2].plot(tel2['Distance'], tel2['Brake'], color=color2)
axs[2].set_ylabel("Brake")
axs[2].grid(True, linestyle='--', alpha=0.7)

axs[3].plot(tel1['Distance'], tel1['RPM'], color=color1)
axs[3].plot(tel2['Distance'], tel2['RPM'], color=color2)
axs[3].set_ylabel("RPM")
axs[3].grid(True, linestyle='--', alpha=0.7)

axs[4].plot(tel1['Distance'], tel1['nGear'], color=color1)
axs[4].plot(tel2['Distance'], tel2['nGear'], color=color2)
axs[4].set_ylabel("Gear")
axs[4].grid(True, linestyle='--', alpha=0.7)

axs[5].plot(ref_tel['Distance'], delta_time, color='lime')
axs[5].set_ylabel("Delta [s]")
axs[5].set_xlabel("Distance [m]")
axs[5].grid(True, linestyle='--', alpha=0.7)

fig.tight_layout()
plt.show()

# ============ BAR PLOT - PILOTI ============
# Giri veloci per ciascun pilota
laps = session.laps.pick_quicklaps()
fastest_laps = laps.sort_values(by='LapTime').drop_duplicates(subset='Driver', keep='first')
fastest_laps = fastest_laps[fastest_laps['Team'].notna()]

min_lap_time = fastest_laps['LapTime'].min()
fastest_laps['Delta'] = fastest_laps['LapTime'] - min_lap_time
fastest_laps = fastest_laps.sort_values(by='Delta', ascending=False)

colors = [team_colors.get(team, 'gray') for team in fastest_laps['Team']]

fig, ax = plt.subplots(figsize=(10, 8))
ax.barh(fastest_laps['Driver'], fastest_laps['Delta'].dt.total_seconds(), color=colors)
ax.set_xlabel("Delta from Fastest Lap [s]")
ax.set_title("Qualifying Delta - Drivers")
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()


# ============ BAR PLOT - TEAM (BEST DRIVER) ============
best_per_team = session.laps.pick_quicklaps().sort_values(by='LapTime').drop_duplicates('Team')
best_per_team = best_per_team[best_per_team['Team'].notna()]
best_per_team['Delta'] = best_per_team['LapTime'] - best_per_team['LapTime'].min()
best_per_team = best_per_team.sort_values(by='Delta', ascending=False)

colors = [team_colors.get(team, 'gray') for team in best_per_team['Team']]

fig, ax = plt.subplots(figsize=(10, 8))
ax.barh(best_per_team['Team'], best_per_team['Delta'].dt.total_seconds(), color=colors)
ax.set_xlabel("Delta from Fastest Team [s]")
ax.set_title("Qualifying Delta - Teams (Best Driver)")
plt.grid(True, linestyle='--', alpha=0.5)
plt.show()

# ============ MINI-SECTOR COMPARISON MAP ============
def prepare_pos_data(lap, tel, label):
    pos = lap.get_pos_data().copy()
    pos['Speed'] = np.interp(pos['Time'].astype('int64'),
                             tel['Time'].astype('int64'),
                             tel['Speed'])
    pos['Distance'] = np.sqrt(pos['X'].diff()**2 + pos['Y'].diff()**2).fillna(0).cumsum()
    pos['Driver'] = label
    return pos

pos1 = prepare_pos_data(lap1, tel1, driver1)
pos2 = prepare_pos_data(lap2, tel2, driver2)
pos_all = pd.concat([pos1, pos2])

total_distance = pos_all['Distance'].max()
minisector_length = total_distance / num_minisectors
pos_all['Minisector'] = pos_all['Distance'].apply(lambda d: int(d // minisector_length))

avg_speed = pos_all.groupby(['Minisector', 'Driver'])['Speed'].mean().reset_index()
fastest = avg_speed.loc[avg_speed.groupby('Minisector')['Speed'].idxmax()]
fastest = fastest[['Minisector', 'Driver']].rename(columns={'Driver': 'Fastest_driver'})

pos_all = pos_all.merge(fastest, on='Minisector')
pos_all = pos_all.sort_values(by='Distance')

pos_all['Color'] = pos_all['Fastest_driver'].map({
    driver1: color1,
    driver2: color2
})

fig, ax = plt.subplots(figsize=(10, 8))
x = np.array(pos_all['X'])
y = np.array(pos_all['Y'])
colors = np.array(pos_all['Color'])

for i in range(len(x) - 1):
    ax.plot(x[i:i+2], y[i:i+2], color=colors[i], linewidth=3)

ax.set_title(f"Mini-Sectors: who is faster per segment")
ax.set_xlabel("X [m]")
ax.set_ylabel("Y [m]")
ax.legend(handles=[
    mpl.lines.Line2D([0], [0], color=color1, lw=3, label=driver1),
    mpl.lines.Line2D([0], [0], color=color2, lw=3, label=driver2)
])
ax.grid(True, linestyle='--', alpha=0.5)
plt.show()






















