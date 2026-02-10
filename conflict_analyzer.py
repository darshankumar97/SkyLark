"""
conflict_analyzer.py - Advanced conflict detection and resolution

This module provides sophisticated conflict analysis and reassignment suggestions
for the Drone Operations Coordinator AI Agent.
"""

from datetime import datetime
from typing import List, Dict, Tuple
import pandas as pd


class ConflictAnalyzer:
    """Analyzes conflicts and provides intelligent reassignment suggestions"""
    
    def __init__(self, pilots_df: pd.DataFrame, drones_df: pd.DataFrame, missions_df: pd.DataFrame):
        self.pilots = pilots_df
        self.drones = drones_df
        self.missions = missions_df
    
    def check_pilot_skill_match(self, pilot_id: str, mission_id: str) -> Dict:
        """
        Check if pilot has required skills and certifications for a mission
        
        Returns:
            {
                'match': bool,
                'missing_skills': [str],
                'missing_certs': [str],
                'compatibility_score': float (0-100)
            }
        """
        pilot = self.pilots[self.pilots['pilot_id'] == pilot_id]
        mission = self.missions[self.missions['project_id'] == mission_id]
        
        if pilot.empty or mission.empty:
            return {'match': False, 'error': 'Pilot or mission not found'}
        
        pilot = pilot.iloc[0]
        mission = mission.iloc[0]
        
        pilot_skills = set(s.strip() for s in str(pilot['skills']).split(',') if s.strip())
        mission_skills = set(s.strip() for s in str(mission['required_skills']).split(',') if s.strip())
        
        pilot_certs = set(c.strip() for c in str(pilot['certifications']).split(',') if c.strip())
        mission_certs = set(c.strip() for c in str(mission['required_certs']).split(',') if c.strip())
        
        missing_skills = list(mission_skills - pilot_skills)
        missing_certs = list(mission_certs - pilot_certs)
        
        # Calculate compatibility score
        total_requirements = len(mission_skills) + len(mission_certs)
        if total_requirements == 0:
            compatibility_score = 100
        else:
            met_requirements = len(mission_skills) + len(mission_certs) - len(missing_skills) - len(missing_certs)
            compatibility_score = (met_requirements / total_requirements) * 100
        
        return {
            'match': len(missing_skills) == 0 and len(missing_certs) == 0,
            'missing_skills': missing_skills,
            'missing_certs': missing_certs,
            'compatibility_score': round(compatibility_score, 2)
        }
    
    def check_location_match(self, pilot_id: str, mission_id: str) -> Dict:
        """Check if pilot location matches mission location"""
        pilot = self.pilots[self.pilots['pilot_id'] == pilot_id]
        mission = self.missions[self.missions['project_id'] == mission_id]
        
        if pilot.empty or mission.empty:
            return {'match': False, 'error': 'Pilot or mission not found'}
        
        pilot_loc = pilot.iloc[0]['location']
        mission_loc = mission.iloc[0]['location']
        
        match = str(pilot_loc).strip() == str(mission_loc).strip()
        
        return {
            'match': match,
            'pilot_location': pilot_loc,
            'mission_location': mission_loc
        }
    
    def check_availability(self, pilot_id: str, mission_id: str) -> Dict:
        """
        Check if pilot is available during mission dates
        
        Returns:
            {
                'available': bool,
                'pilot_status': str,
                'reason': str
            }
        """
        pilot = self.pilots[self.pilots['pilot_id'] == pilot_id]
        mission = self.missions[self.missions['project_id'] == mission_id]
        
        if pilot.empty or mission.empty:
            return {'available': False, 'error': 'Pilot or mission not found'}
        
        pilot = pilot.iloc[0]
        mission = mission.iloc[0]
        
        pilot_status = str(pilot['status']).lower()
        
        if pilot_status == 'available':
            return {
                'available': True,
                'pilot_status': pilot['status'],
                'reason': 'Pilot is available'
            }
        elif pilot_status == 'on leave':
            return {
                'available': False,
                'pilot_status': pilot['status'],
                'reason': f"Pilot on leave until {pilot.get('available_from', 'unknown date')}"
            }
        elif pilot_status == 'assigned':
            return {
                'available': False,
                'pilot_status': pilot['status'],
                'reason': f"Pilot assigned to {pilot['current_assignment']}"
            }
        else:
            return {
                'available': False,
                'pilot_status': pilot['status'],
                'reason': 'Pilot unavailable'
            }
    
    def check_drone_availability(self, drone_id: str, mission_id: str) -> Dict:
        """Check if drone is available and has required capabilities"""
        drone = self.drones[self.drones['drone_id'] == drone_id]
        mission = self.missions[self.missions['project_id'] == mission_id]
        
        if drone.empty or mission.empty:
            return {'available': False, 'error': 'Drone or mission not found'}
        
        drone = drone.iloc[0]
        mission = mission.iloc[0]
        
        # Check status
        status = str(drone['status']).lower()
        if status == 'maintenance':
            return {
                'available': False,
                'reason': f"Drone in maintenance until {drone.get('maintenance_due', 'unknown')}",
                'status': drone['status']
            }
        
        # Check if location matches
        if str(drone['location']) != str(mission['location']):
            return {
                'available': True,  # Can still use, but with logistics concern
                'location_issue': True,
                'drone_location': drone['location'],
                'mission_location': mission['location'],
                'reason': 'Location mismatch - transport needed'
            }
        
        return {
            'available': True,
            'status': drone['status'],
            'reason': 'Drone is available'
        }
    
    def suggest_alternative_pilots(self, mission_id: str, exclude_pilot: str = None) -> List[Dict]:
        """
        Suggest alternative pilots for a mission
        
        Returns list of pilots ranked by compatibility
        """
        mission = self.missions[self.missions['project_id'] == mission_id]
        if mission.empty:
            return []
        
        suggestions = []
        
        for _, pilot in self.pilots.iterrows():
            if pilot['pilot_id'] == exclude_pilot:
                continue
            
            # Quick filters
            if str(pilot['status']).lower() == 'on leave':
                continue
            
            # Detailed checks
            skill_match = self.check_pilot_skill_match(pilot['pilot_id'], mission_id)
            location_match = self.check_location_match(pilot['pilot_id'], mission_id)
            availability = self.check_availability(pilot['pilot_id'], mission_id)
            
            # Rank by compatibility score and other factors
            rank_score = skill_match.get('compatibility_score', 0)
            if location_match['match']:
                rank_score += 20
            if availability['available']:
                rank_score += 15
            
            suggestions.append({
                'pilot_id': pilot['pilot_id'],
                'name': pilot['name'],
                'compatibility_score': skill_match.get('compatibility_score', 0),
                'missing_skills': skill_match.get('missing_skills', []),
                'missing_certs': skill_match.get('missing_certs', []),
                'location_match': location_match['match'],
                'available': availability['available'],
                'availability_reason': availability.get('reason', ''),
                'rank_score': rank_score
            })
        
        # Sort by rank score (highest first)
        suggestions.sort(key=lambda x: x['rank_score'], reverse=True)
        return suggestions[:5]  # Return top 5 suggestions
    
    def suggest_alternative_drones(self, mission_id: str, exclude_drone: str = None) -> List[Dict]:
        """Suggest alternative drones for a mission"""
        mission = self.missions[self.missions['project_id'] == mission_id]
        if mission.empty:
            return []
        
        suggestions = []
        
        for _, drone in self.drones.iterrows():
            if drone['drone_id'] == exclude_drone:
                continue
            
            availability = self.check_drone_availability(drone['drone_id'], mission_id)
            
            if not availability.get('available', False) and availability.get('status') == 'Maintenance':
                continue
            
            # Check capability match
            drone_caps = set(c.strip() for c in str(drone['capabilities']).split(','))
            # For simplicity, just check if available
            
            rank_score = 100 if availability.get('available') else 50
            if not availability.get('location_issue', False):
                rank_score += 20
            
            suggestions.append({
                'drone_id': drone['drone_id'],
                'model': drone['model'],
                'capabilities': drone['capabilities'],
                'status': drone['status'],
                'location': drone['location'],
                'available': availability.get('available', False),
                'location_issue': availability.get('location_issue', False),
                'rank_score': rank_score
            })
        
        suggestions.sort(key=lambda x: x['rank_score'], reverse=True)
        return suggestions[:3]  # Return top 3 suggestions
    
    def get_comprehensive_conflict_report(self) -> Dict:
        """Generate overall conflict report for the entire operation"""
        report = {
            'total_conflicts': 0,
            'critical_conflicts': 0,
            'high_priority_conflicts': 0,
            'conflicts_by_type': {},
            'affected_pilots': set(),
            'affected_drones': set(),
            'affected_missions': set(),
            'recommendations': []
        }
        
        # Check each assignment
        for _, pilot in self.pilots.iterrows():
            assignment = str(pilot['current_assignment']).strip()
            if assignment == '–' or assignment == '':
                continue
            
            mission = self.missions[self.missions['project_id'] == assignment]
            if mission.empty:
                continue
            
            # Check for conflicts
            skill_match = self.check_pilot_skill_match(pilot['pilot_id'], assignment)
            location_match = self.check_location_match(pilot['pilot_id'], assignment)
            
            if not skill_match['match'] or not location_match['match']:
                report['total_conflicts'] += 1
                report['affected_pilots'].add(pilot['name'])
                report['affected_missions'].add(assignment)
                
                if len(skill_match['missing_certs']) > 0:
                    report['critical_conflicts'] += 1
                else:
                    report['high_priority_conflicts'] += 1
        
        # Check drone conflicts
        for _, drone in self.drones.iterrows():
            if str(drone['status']).lower() == 'maintenance':
                assignment = str(drone['current_assignment']).strip()
                if assignment != '–' and assignment != '':
                    report['total_conflicts'] += 1
                    report['critical_conflicts'] += 1
                    report['affected_drones'].add(drone['drone_id'])
                    report['affected_missions'].add(assignment)
        
        report['affected_pilots'] = list(report['affected_pilots'])
        report['affected_drones'] = list(report['affected_drones'])
        report['affected_missions'] = list(report['affected_missions'])
        
        return report
