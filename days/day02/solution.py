"""Advent of Code 2026, day 2: https://adventofcode.com/2026/day/2"""

import numpy as np

from utils import charList

WAYPOINT_ORDER = ['r', 'o', 'y', 'g', 'b', 'v']

def sortWaypoints(waypoint_list):
    way_array = np.array(waypoint_list)
    unique = np.unique_counts(way_array)

    unique_values = unique.values.tolist()
    unique_counts = unique.counts.tolist()

    char_i = (unique_values.index('r'))
    cur_char = unique_values.pop(char_i)
    cur_count = unique_counts.pop(char_i)
    sorted_waypoints = [cur_char] * cur_count

    while len(unique_values) > 0:
        max_dist = 0
        next_char = None
        for c in unique_values:
            dist = dist2next(cur_char, c)
            if dist > max_dist:
                max_dist = dist
                next_char = c

        char_i = (unique_values.index(next_char))
        cur_char = unique_values.pop(char_i)
        cur_count = unique_counts.pop(char_i)
        sorted_waypoints += [cur_char] * cur_count
        
    return sorted_waypoints
        

def dist2next(current_char, next_char):
    current = WAYPOINT_ORDER.index(current_char)
    next = WAYPOINT_ORDER.index(next_char)

    if next > current:
        distance = next - current
    else: 
        distance = 6 + next - current
    
    return distance

def parse(raw: str):
    return charList(raw)


def part1(raw: str):
    data = parse(raw)
    prev = "r"
    dist_sum = 0
    for next in data:
        dist_sum += dist2next(prev, next)
        prev = next

    return dist_sum


def part2(raw: str):
    data = parse(raw)
    data = sortWaypoints(data)
    prev = 'r'
    dist_sum = 0
    for next in data:
        dist_sum += dist2next(prev, next)
        prev = next

    return dist_sum
