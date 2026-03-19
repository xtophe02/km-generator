import random
from datetime import datetime, timedelta, date
from typing import List, Dict, Union
import logging
import pandas as pd
from utils.distance import DistanceCalculator
from utils.db_operations import DatabaseManager, CodeSitesManager
from config import DATABASE_PATH
import streamlit as st

logger = logging.getLogger(__name__)


class TripGenerator:
    """Generate trips based on office location and target kilometers."""

    def __init__(self, office_address: str, target_kilometers: float, table_name: str, consultant_name: str = None, _shared_state: dict = None):
        """Initialize TripGenerator.

        _shared_state: optional dict with 'distance_calculator', 'code_sites', 'site_round_trips'
                       to reuse across batch runs (avoids reloading cached distances each time).
        """
        self.office_address = office_address
        self.target_kilometers = target_kilometers
        self.table_name = table_name
        self.consultant_name = consultant_name

        self.current_kilometers = 0
        self.trips = []

        # Reuse shared state if provided (batch mode)
        if _shared_state and _shared_state.get('table_name') == table_name and _shared_state.get('office_address') == office_address:
            self.distance_calculator = _shared_state['distance_calculator']
            self.code_sites = _shared_state['code_sites']
            self._site_round_trips = _shared_state['site_round_trips']
            self.db_manager = _shared_state['db_manager']
            self.code_sites_manager = _shared_state['code_sites_manager']
            logger.info(f"Reusing shared state ({len(self._site_round_trips)} pre-computed round trips)")
        else:
            self.distance_calculator = DistanceCalculator()
            self.db_manager = DatabaseManager(DATABASE_PATH)
            self.code_sites_manager = CodeSitesManager(self.db_manager)
            self.code_sites = self.code_sites_manager.get_sites(self.table_name)

            if not self.code_sites:
                error_msg = f"No code sites found in table '{self.table_name}'. Please add code sites before generating trips."
                logger.error(error_msg)
                raise ValueError(error_msg)

            logger.info("Building distance matrix for all locations...")
            site_addresses = [site['address'] for site in self.code_sites]
            self.distance_calculator.build_distance_matrix(
                office_address,
                site_addresses
            )
            logger.info("Distance matrix built and cached")

            # Pre-compute round-trip distances for all sites
            MAX_SITES_PRECOMPUTE = 500
            self._site_round_trips = []

            if len(self.code_sites) > MAX_SITES_PRECOMPUTE:
                cache = self.distance_calculator.memory_cache
                cached_sites = []
                uncached_sites = []
                for site in self.code_sites:
                    key_out = f"{self.office_address}|{site['address']}"
                    key_back = f"{site['address']}|{self.office_address}"
                    if key_out in cache and key_back in cache:
                        cached_sites.append(site)
                    else:
                        uncached_sites.append(site)

                sites_to_compute = cached_sites[:]
                remaining_slots = MAX_SITES_PRECOMPUTE - len(cached_sites)
                if remaining_slots > 0 and uncached_sites:
                    sites_to_compute.extend(random.sample(uncached_sites, min(remaining_slots, len(uncached_sites))))

                logger.info(f"Large table ({len(self.code_sites)} sites): using {len(cached_sites)} cached + "
                           f"{len(sites_to_compute) - len(cached_sites)} sampled for pre-compute")
            else:
                sites_to_compute = self.code_sites

            for site in sites_to_compute:
                d_out = self._get_distance(self.office_address, site['address'])
                d_back = self._get_distance(site['address'], self.office_address)
                rt = round(d_out + d_back, 2)
                if rt > 0:
                    self._site_round_trips.append({
                        'site': site,
                        'd_out': round(d_out, 2),
                        'd_back': round(d_back, 2),
                        'round_trip': rt
                    })
            self._site_round_trips.sort(key=lambda x: x['round_trip'])

        if self._site_round_trips:
            self._min_rt = self._site_round_trips[0]['round_trip']
            self._max_rt = self._site_round_trips[-1]['round_trip']
            self._avg_rt = sum(e['round_trip'] for e in self._site_round_trips) / len(self._site_round_trips)
        else:
            self._min_rt = self._max_rt = self._avg_rt = 0

    def get_shared_state(self) -> dict:
        """Export shared state for reuse in batch mode."""
        return {
            'distance_calculator': self.distance_calculator,
            'code_sites': self.code_sites,
            'site_round_trips': self._site_round_trips,
            'db_manager': self.db_manager,
            'code_sites_manager': self.code_sites_manager,
            'table_name': self.table_name,
            'office_address': self.office_address,
        }

    def _get_distance(self, start: str, end: str) -> float:
        """Calculate distance between two addresses."""
        distance, is_accurate = self.distance_calculator.calculate_distance(start, end)
        if not is_accurate:
            logger.warning(f"Using estimated distance: {start} -> {end}")
        return distance

    def _is_holiday(self, date_obj: Union[datetime, date]) -> bool:
        """Check if a date is a holiday or weekend."""
        if isinstance(date_obj, (date, datetime)):
            if isinstance(date_obj, date) and not isinstance(date_obj, datetime):
                date_obj = datetime.combine(date_obj, datetime.min.time())

        if date_obj.weekday() >= 5:
            return True

        year = date_obj.year

        holidays = [
            f"{year}-01-01",  # New Year's Day
            f"{year}-05-01",  # Labor Day
            f"{year}-07-21",  # National Day
            f"{year}-08-15",  # Assumption Day
            f"{year}-11-01",  # All Saints' Day
            f"{year}-11-11",  # Armistice Day
            f"{year}-12-25",  # Christmas Day
        ]

        easter = self._get_easter_date(year)
        easter_holidays = [
            easter,
            easter + timedelta(days=1),   # Easter Monday
            easter + timedelta(days=39),  # Ascension Day
            easter + timedelta(days=50),  # Pentecost Monday
        ]

        holiday_dates = holidays + [d.strftime('%Y-%m-%d') for d in easter_holidays]
        return date_obj.strftime('%Y-%m-%d') in holiday_dates

    def _is_workday(self, input_date: Union[datetime, date]) -> bool:
        """Check if date is a workday (Mon-Fri, not holiday)."""
        check_date = input_date.date() if isinstance(input_date, datetime) else input_date
        return check_date.weekday() < 5 and not self._is_holiday(check_date)

    def _get_easter_date(self, year: int) -> date:
        """Calculate Easter Sunday for a given year using Butcher's algorithm."""
        a = year % 19
        b = year // 100
        c = year % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        l = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * l) // 451

        month = (h + l - 7 * m + 114) // 31
        day = ((h + l - 7 * m + 114) % 31) + 1

        return date(year, month, day)

    def _make_trip(self, trip_date: datetime, site_entry: dict) -> Dict:
        """Create a trip using real cached distances (no adjustment)."""
        site = site_entry['site']
        return {
            'date': trip_date.strftime('%Y-%m-%d'),
            'start_address': self.office_address,
            'sites': [{
                'code': site['code'],
                'address': site['address'],
                'distance': site_entry['d_out']
            }],
            'return_distance': site_entry['d_back'],
            'total_distance': site_entry['round_trip']
        }

    def _make_multi_site_trip(self, trip_date: datetime, site_entries: list) -> Dict:
        """Create a trip visiting multiple sites with real distances.
        Route: office -> site1 -> site2 -> ... -> office
        Uses site-to-site real distances where cached, falls back to
        outbound of second site as estimate.
        """
        sites_data = []
        total = 0.0

        for idx, entry in enumerate(site_entries):
            if idx == 0:
                dist = entry['d_out']  # office -> first site
            else:
                # site_prev -> site_current: get real distance
                prev_addr = site_entries[idx - 1]['site']['address']
                cur_addr = entry['site']['address']
                dist = round(self._get_distance(prev_addr, cur_addr), 2)
                if dist <= 0:
                    dist = entry['d_out']  # fallback

            sites_data.append({
                'code': entry['site']['code'],
                'address': entry['site']['address'],
                'distance': round(dist, 2)
            })
            total += dist

        # Return from last site to office
        return_dist = site_entries[-1]['d_back']
        total += return_dist

        return {
            'date': trip_date.strftime('%Y-%m-%d'),
            'start_address': self.office_address,
            'sites': sites_data,
            'return_distance': round(return_dist, 2),
            'total_distance': round(total, 2)
        }

    def _make_adjusted_trip(self, trip_date: datetime, site_entry: dict, target_total: float) -> Dict:
        """Create a trip with real outbound distance but adjusted return leg.

        target_total is the exact total distance this trip must have.
        The outbound leg uses the real distance; the return leg absorbs the difference.
        """
        site = site_entry['site']
        d_out = site_entry['d_out']
        adjusted_return = round(target_total - d_out, 2)

        return {
            'date': trip_date.strftime('%Y-%m-%d'),
            'start_address': self.office_address,
            'sites': [{
                'code': site['code'],
                'address': site['address'],
                'distance': d_out
            }],
            'return_distance': adjusted_return,
            'total_distance': round(d_out + adjusted_return, 2)
        }

    def _find_adjusted_site(self, remaining: float, max_deviation: float = 0.50) -> dict:
        """Find a site for the adjusted last trip.

        The site's outbound must be < remaining, and the adjusted return
        (remaining - outbound) should be within max_deviation of the real return.
        Returns the best site entry, or None.
        """
        best_site = None
        best_dev = float('inf')

        shuffled = self._site_round_trips[:]
        random.shuffle(shuffled)

        for entry in shuffled:
            d_out = entry['d_out']
            d_back_real = entry['d_back']

            if d_out >= remaining or d_out <= 0:
                continue

            adjusted_return = remaining - d_out
            if adjusted_return <= 0:
                continue

            if d_back_real > 0:
                dev = abs(adjusted_return - d_back_real) / d_back_real
            else:
                dev = float('inf')

            if dev < best_dev:
                best_site = entry
                best_dev = dev

        # Return None if best deviation exceeds max_deviation
        # (caller can retry with relaxed threshold or accept anyway)
        if best_site is not None and best_dev <= max_deviation:
            return best_site

        # Over threshold -- return None so caller keeps adding real trips
        return None

    def generate_trips(self, start_date: Union[datetime, date]) -> List[Dict]:
        """Generate trips to exactly match target kilometers.

        Strategy:
        1. Compute how many workdays are available and ideal trip count.
        2. Add real-distance trips one by one, stopping when remaining gap
           is in the range where one adjusted trip can close it (within 50%
           return-leg deviation).
        3. Final trip: real outbound + adjusted return = exact remaining gap.
        4. Floating-point residual fix guarantees exact cent match.
        """
        try:
            if isinstance(start_date, date):
                start_date = datetime.combine(start_date, datetime.min.time())

            self.target_kilometers = round(self.target_kilometers, 2)
            target = self.target_kilometers

            # Get workdays for the month
            month_start = start_date.replace(day=1)
            if month_start.month == 12:
                next_month = month_start.replace(year=month_start.year + 1, month=1)
            else:
                next_month = month_start.replace(month=month_start.month + 1)
            month_end = next_month - timedelta(days=1)

            workdays = []
            current_date = month_start
            while current_date <= month_end:
                if self._is_workday(current_date):
                    workdays.append(current_date)
                current_date += timedelta(days=1)

            if not workdays:
                logger.error("No workdays found in the selected month")
                return []

            if not self._site_round_trips:
                logger.error("No valid round-trip distances computed")
                return []

            # --- Step 1: Determine how many trips we want ---
            estimated_trips = max(2, round(target / self._avg_rt))
            num_trips = min(estimated_trips, len(workdays))
            num_trips = max(2, num_trips)

            # Determine if we need multi-site trips (2 sites per day)
            # to reach the target within available workdays
            need_per_day = target / min(num_trips, len(workdays))
            use_multi_site = need_per_day > self._max_rt * 0.7

            # Select workdays spread across the month
            if num_trips >= len(workdays):
                selected_workdays = workdays[:]
                num_trips = len(workdays)
            else:
                step = len(workdays) / num_trips
                selected_workdays = [workdays[int(i * step)] for i in range(num_trips)]

            # --- Step 2: Add real trips, stop when remaining is closeable ---
            trips = []
            total_distance = 0.0

            # We want each real trip's distance to be roughly:
            #   target / num_trips (so the last adjusted trip is similar size)
            ideal_per_trip = target / num_trips

            for i in range(len(selected_workdays)):
                remaining = round(target - total_distance, 2)

                # Can we close the gap with one adjusted trip?
                # Check: is there a site where outbound < remaining and
                # adjusted return is within 50% of real return?
                if len(trips) >= 1:  # need at least 1 real trip before the adjusted one
                    candidate = self._find_adjusted_site(remaining, max_deviation=0.50)
                    if candidate is not None:
                        # Check if remaining is "close enough" to a normal round-trip
                        # i.e. we've accumulated enough real trips
                        # Stop adding real trips if we have at least N-1 trips OR
                        # remaining is within a reasonable single-trip range
                        min_sensible = self._min_rt * 0.5
                        max_sensible = self._max_rt * 1.5
                        if (len(trips) >= num_trips - 1) or (min_sensible <= remaining <= max_sensible):
                            # Close it with the adjusted trip
                            last_trip = self._make_adjusted_trip(selected_workdays[i], candidate, remaining)
                            trips.append(last_trip)
                            total_distance += last_trip['total_distance']
                            break

                # Pick a site with round-trip close to ideal_per_trip
                # but also ensure we don't overshoot (leave room for at least
                # one more trip with the minimum round-trip)
                max_allowed = remaining - self._min_rt * 0.5
                if max_allowed <= 0:
                    # Not enough room -- force close with adjusted trip
                    candidate = self._find_adjusted_site(remaining, max_deviation=1.0)
                    if candidate and remaining > candidate['d_out']:
                        last_trip = self._make_adjusted_trip(selected_workdays[i], candidate, remaining)
                        trips.append(last_trip)
                        total_distance += last_trip['total_distance']
                    break

                # Find candidates close to ideal_per_trip but under max_allowed
                candidates = [
                    e for e in self._site_round_trips
                    if e['round_trip'] <= max_allowed
                    and ideal_per_trip * 0.5 <= e['round_trip'] <= ideal_per_trip * 1.5
                ]
                if not candidates:
                    # Broaden: any site under max_allowed
                    candidates = [
                        e for e in self._site_round_trips
                        if e['round_trip'] <= max_allowed
                    ]
                if not candidates:
                    # Everything overshoots -- force adjusted trip
                    candidate = self._find_adjusted_site(remaining, max_deviation=1.0)
                    if candidate and remaining > candidate['d_out']:
                        last_trip = self._make_adjusted_trip(selected_workdays[i], candidate, remaining)
                        trips.append(last_trip)
                        total_distance += last_trip['total_distance']
                    break

                # For high targets, use multi-site trips (2 sites per day)
                if use_multi_site and len(candidates) >= 2:
                    # Pick 2 sites whose combined distance is close to ideal_per_trip
                    random.shuffle(candidates)
                    site_a = candidates[0]
                    # Find a second site that, combined, is close to ideal
                    best_b = None
                    best_diff = float('inf')
                    for c in candidates[1:20]:  # check up to 20 candidates
                        combined = site_a['d_out'] + c['d_out'] + c['d_back']
                        # Estimate site_a->site_b distance as ~half of site_b outbound
                        diff = abs(combined - ideal_per_trip)
                        if diff < best_diff:
                            best_b = c
                            best_diff = diff
                    if best_b:
                        trip = self._make_multi_site_trip(selected_workdays[i], [site_a, best_b])
                        if trip['total_distance'] <= max_allowed:
                            trips.append(trip)
                            total_distance += trip['total_distance']
                            continue
                    # Fallback to single site if multi didn't work
                    site_entry = random.choice(candidates)
                elif ideal_per_trip > self._avg_rt * 1.2:
                    # Prefer longer single sites
                    candidates.sort(key=lambda e: e['round_trip'], reverse=True)
                    top_n = max(1, len(candidates) // 3)
                    site_entry = random.choice(candidates[:top_n])
                else:
                    site_entry = random.choice(candidates)
                trip = self._make_trip(selected_workdays[i], site_entry)
                trips.append(trip)
                total_distance += trip['total_distance']

            # --- Step 3: If we used all workdays without closing, add adjusted trip ---
            remaining = round(target - total_distance, 2)
            if remaining > 0 and abs(remaining) > 0.01:
                # We ran out of workdays but still have a gap.
                # Try to close by adjusting the last trip's return leg.
                if trips:
                    last = trips[-1]
                    last_site_entry = None
                    # Find the site entry for the last trip
                    for e in self._site_round_trips:
                        if e['site']['code'] == last['sites'][0]['code']:
                            last_site_entry = e
                            break

                    if last_site_entry:
                        new_return = round(last['return_distance'] + remaining, 2)
                        real_return = last_site_entry['d_back']
                        if real_return > 0:
                            dev = abs(new_return - real_return) / real_return
                        else:
                            dev = float('inf')

                        # Accept if deviation is reasonable (under 80%)
                        if dev <= 0.80 and new_return > 0:
                            last['return_distance'] = new_return
                            last['total_distance'] = round(
                                sum(s['distance'] for s in last['sites']) + last['return_distance'], 2
                            )
                            total_distance = sum(t['total_distance'] for t in trips)

            # --- Step 4: Floating-point residual fix ---
            residual = round(target - sum(t['total_distance'] for t in trips), 2)
            if residual != 0.0 and trips:
                last = trips[-1]
                last['return_distance'] = round(last['return_distance'] + residual, 2)
                last['total_distance'] = round(
                    sum(s['distance'] for s in last['sites']) + last['return_distance'], 2
                )

            # Sort by date
            trips.sort(key=lambda x: x['date'])

            final_total = round(sum(t['total_distance'] for t in trips), 2)
            deviation = round(final_total - target, 2)
            logger.info(f"Generated {len(trips)} trips, total: {final_total:.2f}km "
                       f"(target: {target}km, deviation: {deviation:+.2f}km)")
            return trips

        except Exception as e:
            logger.error(f"Error generating trips: {e}")
            return []


def format_trips_report(trips: List[Dict]) -> pd.DataFrame:
    """Format trips into a readable DataFrame."""
    records = []

    for trip in trips:
        try:
            trip_date = trip.get('date')

            if isinstance(trip_date, str):
                try:
                    trip_date = datetime.strptime(trip_date, '%Y-%m-%d').strftime('%Y-%m-%d')
                except ValueError as e:
                    logger.error(f"Date parsing error: {e}")
                    trip_date = str(trip_date)
            elif isinstance(trip_date, (datetime, date)):
                trip_date = trip_date.strftime('%Y-%m-%d')
            else:
                trip_date = str(trip_date)

            for site in trip.get('sites', []):
                record = {
                    'Date': trip_date,
                    'Start': trip.get('start_address', ''),
                    'Site Code': site.get('code', ''),
                    'Site Address': site.get('address', ''),
                    'Distance to Site': site.get('distance', 0),
                    'Return Distance': trip.get('return_distance', 0) if site == trip['sites'][-1] else 0,
                    'Trip Total': trip.get('total_distance', 0)
                }
                records.append(record)

        except Exception as e:
            logger.error(f"Error formatting trip: {e}", exc_info=True)
            continue

    if not records:
        raise ValueError("No valid trips to format")

    return pd.DataFrame(records)
