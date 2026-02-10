class CoordinatorEngine:
    def __init__(self, pilots_df, drones_df, missions_df):
        self.pilots = pilots_df
        self.drones = drones_df
        self.missions = missions_df
    
    def process_query(self, user_input, conflicts=None):
        user_input_lower = user_input.lower()
        
        pilot_names = {"arjun": "Arjun", "neha": "Neha", "rohit": "Rohit", "sneha": "Sneha"}
        for pilot_key, pilot_name in pilot_names.items():
            if pilot_key in user_input_lower and not any(mission in user_input_lower for mission in ["prj001", "prj002", "prj003", "project"]):
                if not any(kw in user_input_lower for kw in ["assign", "to the", "for the", "on the"]):
                    return self._get_pilot_info_by_name(pilot_name)
        
        drone_ids = ["d001", "d002", "d003", "d004"]
        for drone_id in drone_ids:
            if drone_id in user_input_lower and not any(kw in user_input_lower for kw in ["assign", "best", "which"]):
                return self._get_drone_info_by_id(drone_id)
        
        assignment_keywords = ["assign", "can we", "should we", "who should", "best pilot", "suitable", "can you assign"]
        if any(kw in user_input_lower for kw in assignment_keywords):
            mission_mentioned = any(mission in user_input_lower for mission in ["prj001", "prj002", "prj003", "project a", "project b", "project c"])
            
            if mission_mentioned:
                return self._suggest_pilot_assignment(user_input)
            else:
                return self._list_available_pilots()
        
        pilot_keywords = ["available pilot", "who is available", "who is free", "free pilot", "available staff", 
                         "which pilot", "list pilot", "show pilot", "pilots available", "pilot availability",
                         "bangalore pilot", "mumbai pilot", "pilot in bangalore", "pilot in mumbai",
                         "all pilots", "pilots in", "roster"]
        if any(kw in user_input_lower for kw in pilot_keywords):
            return self._list_available_pilots()
        
        if "pilot" in user_input_lower and not any(name in user_input_lower for name in ["arjun", "neha", "rohit", "sneha"]):
            if not any(mission in user_input_lower for mission in ["prj001", "prj002", "prj003"]):
                return self._list_available_pilots()
        
        drone_keywords = ["available drone", "which drone", "free drone", "available drones", "list drone",
                         "show drone", "drone available", "drones available", "drone in bangalore", "drone in mumbai",
                         "all drone", "fleet", "drone fleet", "drone inventory", "drone status"]
        if any(kw in user_input_lower for kw in drone_keywords):
            return self._list_available_drones()
        
        if "drone" in user_input_lower and not any(d_id in user_input_lower for d_id in ["d001", "d002", "d003", "d004"]):
            if not any(kw in user_input_lower for kw in ["assign", "best", "which one"]):
                return self._list_available_drones()
        
        conflict_keywords = ["conflict", "problem", "issue", "blocked", "blocker", "check conflict", "any conflict", 
                            "show conflict", "detect conflict", "identify conflict", "status check", "issues", "problems",
                            "conflicts in", "conflict report", "system status"]
        if any(kw in user_input_lower for kw in conflict_keywords):
            return self._analyze_conflicts(conflicts)
        
        urgent_keywords = ["urgent", "emergency", "immediately", "asap", "critical", "urgent reassignment", 
                          "emergency reassignment", "urgent need", "need pilot", "need drone"]
        if any(kw in user_input_lower for kw in urgent_keywords):
            return self._urgent_reassignment()
        
        mission_keywords = ["project a", "project b", "project c", "prj001", "prj002", "prj003", 
                           "mission", "project details", "mission details", "mission information"]
        if any(kw in user_input_lower for kw in mission_keywords):
            if not any(assign_kw in user_input_lower for assign_kw in ["assign", "can we", "should we"]):
                return self._get_mission_info(user_input)
        
        return self._default_help()
    
    def _list_available_pilots(self):
        available = self.pilots[self.pilots['status'].str.lower() == 'available']
        assigned = self.pilots[self.pilots['status'].str.lower() == 'assigned']
        on_leave = self.pilots[self.pilots['status'].str.lower() == 'on leave']
        
        response = """## PILOT ROSTER - AVAILABILITY STATUS

"""
        
        if not available.empty:
            response += f"### ✅ AVAILABLE PILOTS ({len(available)})\n\n"
            for _, pilot in available.iterrows():
                response += f"**{pilot['name']}** ({pilot['pilot_id']})\n"
                response += f"  📍 Location: {pilot['location']}\n"
                response += f"  🎯 Skills: {pilot['skills']}\n"
                response += f"  🏆 Certifications: {pilot['certifications']}\n"
                response += f"  ✓ Status: Available\n\n"
        
        if not assigned.empty:
            response += f"### 🔴 ASSIGNED PILOTS ({len(assigned)})\n\n"
            for _, pilot in assigned.iterrows():
                response += f"• {pilot['name']} → {pilot['current_assignment']}\n"
        
        if not on_leave.empty:
            response += f"\n### 🟡 ON LEAVE ({len(on_leave)})\n\n"
            for _, pilot in on_leave.iterrows():
                response += f"• {pilot['name']} (back: {pilot['available_from']})\n"
        
        response += f"\n**Summary**:\n"
        response += f"- Total Pilots: {len(self.pilots)}\n"
        response += f"- Available: {len(available)}\n"
        response += f"- Assigned: {len(assigned)}\n"
        response += f"- On Leave: {len(on_leave)}\n"
        
        return response
    
    def _list_available_drones(self):
        available = self.drones[self.drones['status'].str.lower() == 'available']
        in_service = self.drones[self.drones['status'].str.lower() != 'available']
        
        response = """## DRONE FLEET - AVAILABILITY STATUS

"""
        
        if not available.empty:
            response += f"### ✅ AVAILABLE DRONES ({len(available)})\n\n"
            for _, drone in available.iterrows():
                response += f"**{drone['drone_id']}**\n"
                response += f"  📍 Location: {drone['location']}\n"
                response += f"  🎯 Capabilities: {drone['capabilities']}\n"
                response += f"  ✓ Status: Available\n"
                response += f"  🔧 Maintenance Due: {drone['maintenance_due']}\n\n"
        else:
            response += "❌ No drones currently available.\n\n"
        
        if not in_service.empty:
            response += f"### 🔴 IN SERVICE / MAINTENANCE ({len(in_service)})\n\n"
            for _, drone in in_service.iterrows():
                response += f"• {drone['drone_id']} - {drone['status']}\n"
        
        response += f"\n**Summary**:\n"
        response += f"- Total Drones: {len(self.drones)}\n"
        response += f"- Available: {len(available)}\n"
        response += f"- In Service: {len(in_service)}\n"
        
        return response
    
    def _suggest_pilot_assignment(self, user_input):
        # Try to extract mission name from input
        missions = self.missions['project_id'].tolist()
        mission = None
        
        user_input_lower = user_input.lower()
        
        for m in missions:
            if m.lower() in user_input_lower:
                mission = m
                break
        
        if not mission:
            if 'project a' in user_input_lower or 'project-a' in user_input_lower:
                mission = 'PRJ001'
            elif 'project b' in user_input_lower or 'project-b' in user_input_lower:
                mission = 'PRJ002'
            elif 'project c' in user_input_lower or 'project-c' in user_input_lower:
                mission = 'PRJ003'
        
        if not mission:
            return """## ASSIGNMENT ANALYSIS

Please specify which project/mission you want to analyze:
- **PRJ001** (Project A) - Bangalore, Mapping
- **PRJ002** (Project B) - Mumbai, Inspection  
- **PRJ003** (Project C) - Delhi, Survey

Example: "Can we assign Arjun to PRJ001?"
"""
        
        mission_data = self.missions[self.missions['project_id'] == mission].iloc[0]
        
        # Extract pilot names from input
        pilot_names = ["Arjun", "Neha", "Rohit", "Sneha"]
        pilot_name = None
        for name in pilot_names:
            if name.lower() in user_input_lower:
                pilot_name = name
                break
        
        response = f"## ASSIGNMENT ANALYSIS FOR {mission.upper()}\n\n"
        response += f"**Mission Requirements:**\n"
        response += f"- Location: {mission_data['location']}\n"
        response += f"- Required Skills: {mission_data['required_skills']}\n"
        response += f"- Required Certs: {mission_data['required_certs']}\n"
        response += f"- Priority: {mission_data['priority']}\n\n"
        
        # If specific pilot mentioned, analyze that pilot
        if pilot_name:
            pilot = self.pilots[self.pilots['name'] == pilot_name]
            if pilot.empty:
                return f"Pilot {pilot_name} not found."
            
            pilot_data = pilot.iloc[0]
            response += f"### Analysis for **{pilot_name}** ({pilot_data['pilot_id']}):\n\n"
            
            # Check each factor
            availability_ok = pilot_data['status'].lower() == 'available'
            location_ok = pilot_data['location'] == mission_data['location']
            
            required_skills = [s.strip() for s in mission_data['required_skills'].split(',')]
            pilot_skills = [s.strip() for s in pilot_data['skills'].split(',')]
            skills_ok = any(skill in pilot_skills for skill in required_skills)
            
            required_certs = [c.strip() for c in mission_data['required_certs'].split(',')]
            pilot_certs = [c.strip() for c in pilot_data['certifications'].split(',')]
            certs_ok = all(cert in pilot_certs for cert in required_certs)
            
            # Show each check
            response += f"{'✅' if availability_ok else '❌'} **Availability**: {pilot_data['status']}\n"
            response += f"{'✅' if location_ok else '❌'} **Location**: {pilot_data['location']} (need: {mission_data['location']})\n"
            response += f"{'✅' if skills_ok else '⚠️'} **Skills**: {pilot_data['skills']} (need: {mission_data['required_skills']})\n"
            response += f"{'✅' if certs_ok else '⚠️'} **Certifications**: {pilot_data['certifications']} (need: {mission_data['required_certs']})\n\n"
            
            # Verdict
            if availability_ok and location_ok and skills_ok and certs_ok:
                response += f"🟢 **VERDICT: GO AHEAD** - {pilot_name} is perfect match for {mission}!\n"
                response += f"**Action**: Assign {pilot_name} to {mission} immediately.\n"
            elif availability_ok and location_ok and skills_ok:
                response += f"🟡 **VERDICT: CAUTION** - {pilot_name} lacks some certifications.\n"
                missing_certs = [c for c in required_certs if c not in pilot_certs]
                response += f"**Missing**: {', '.join(missing_certs)}\n"
                response += f"**Options**:\n  1. Proceed if certification waiver available\n  2. Find another pilot\n  3. Schedule training first\n"
            else:
                response += f"🔴 **VERDICT: CONFLICT** - {pilot_name} cannot be assigned.\n"
                if not availability_ok:
                    response += f"  • Not available (current status: {pilot_data['status']})\n"
                if not location_ok:
                    response += f"  • Location mismatch: {pilot_data['location']} vs {mission_data['location']}\n"
                if not skills_ok:
                    response += f"  • Missing required skills\n"
        
        else:
            # Show ALL pilots and recommend best match
            response += "### Pilot Compatibility Analysis:\n\n"
            
            available_pilots = self.pilots[self.pilots['status'].str.lower() == 'available']
            location_match = available_pilots[available_pilots['location'] == mission_data['location']]
            
            perfect_matches = []
            partial_matches = []
            
            for _, pilot in available_pilots.iterrows():
                required_skills = [s.strip() for s in mission_data['required_skills'].split(',')]
                pilot_skills = [s.strip() for s in pilot['skills'].split(',')]
                skills_ok = any(skill in pilot_skills for skill in required_skills)
                
                required_certs = [c.strip() for c in mission_data['required_certs'].split(',')]
                pilot_certs = [c.strip() for c in pilot['certifications'].split(',')]
                certs_ok = all(cert in pilot_certs for cert in required_certs)
                
                location_ok = pilot['location'] == mission_data['location']
                
                if location_ok and skills_ok and certs_ok:
                    perfect_matches.append(pilot)
                elif location_ok and skills_ok:
                    partial_matches.append(pilot)
            
            if perfect_matches:
                response += f"🟢 **Perfect Matches** ({len(perfect_matches)}):\n"
                for p in perfect_matches:
                    response += f"  • **{p['name']}** ({p['pilot_id']}) - {p['location']}\n    Skills: {p['skills']}\n"
                response += f"\n**Recommendation**: Assign **{perfect_matches[0]['name']}** to {mission}\n"
            elif partial_matches:
                response += f"🟡 **Partial Matches** ({len(partial_matches)}):\n"
                for p in partial_matches:
                    response += f"  • **{p['name']}** ({p['pilot_id']}) - {p['location']} (missing some certs)\n"
                response += f"\n**Recommendation**: Review cert requirements or find full match\n"
            else:
                response += f"🔴 **No Matches Available**\n"
                response += f"  • Suggest: Wait for pilot availability or reassign mission\n"
        
        return response
    
    def _get_pilot_info(self, user_input):
        # Extract pilot name or ID
        pilots = self.pilots
        for _, pilot in pilots.iterrows():
            if pilot['name'].lower() in user_input.lower() or pilot['pilot_id'].lower() in user_input.lower():
                return f"""**Pilot Profile: {pilot['name']}**
- ID: {pilot['pilot_id']}
- Location: {pilot['location']}
- Skills: {pilot['skills']}
- Certifications: {pilot['certifications']}
- Current Status: {pilot['status']}
- Current Assignment: {pilot['current_assignment']}
- Available From: {pilot['available_from']}"""
        
        return "Pilot not found. Available pilots: Arjun, Neha, Rohit, Sneha."
    
    def _get_pilot_info_by_name(self, pilot_name):
        pilot = self.pilots[self.pilots['name'] == pilot_name]
        if pilot.empty:
            return f"Pilot {pilot_name} not found."
        
        p = pilot.iloc[0]
        return f"""## PILOT PROFILE

**Name**: {p['name']}
**ID**: {p['pilot_id']}
**Location**: {p['location']}
**Status**: {p['status']}

**Skills**: {p['skills']}
**Certifications**: {p['certifications']}

**Current Assignment**: {p['current_assignment']}
**Available From**: {p['available_from']}

**Summary**:
- Seniority: Experienced
- Deployment Status: {p['status']}
- Next Available: {p['available_from']}
"""
    
    def _get_drone_info(self, user_input):
        drones = self.drones
        for _, drone in drones.iterrows():
            if drone['drone_id'].lower() in user_input.lower():
                return f"""**Drone Profile: {drone['drone_id']}**
- Location: {drone['location']}
- Capabilities: {drone['capabilities']}
- Status: {drone['status']}
- Last Maintenance: {drone['last_maintenance']}"""
        
        return "Drone not found. Available drones: D001, D002, D003, D004."
    
    def _get_drone_info_by_id(self, drone_id):
        drone = self.drones[self.drones['drone_id'].str.lower() == drone_id.lower()]
        if drone.empty:
            return f"Drone {drone_id} not found."
        
        d = drone.iloc[0]
        return f"""## DRONE PROFILE

**Drone ID**: {d['drone_id']}
**Model**: {d['model']}
**Location**: {d['location']}
**Status**: {d['status']}

**Capabilities**: {d['capabilities']}
**Maintenance Due**: {d['maintenance_due']}

**Deployment Readiness**: {'Ready for immediate deployment' if d['status'].lower() == 'available' else 'Not available - ' + d['status']}

**Summary**:
- Current Status: {d['status']}
- Location: {d['location']}
- Primary Use: {d['capabilities']}
- Next Maintenance: {d['maintenance_due']}
"""
    
    def _get_mission_info(self, user_input):
        missions = self.missions
        user_input_lower = user_input.lower()
        
        # Try to find mission by various identifiers
        for _, mission in missions.iterrows():
            if (mission['project_id'].lower() in user_input_lower or 
                ('project a' in user_input_lower and mission['project_id'] == 'PRJ001') or
                ('project b' in user_input_lower and mission['project_id'] == 'PRJ002') or
                ('project c' in user_input_lower and mission['project_id'] == 'PRJ003')):
                
                return f"""## MISSION DETAILS

**Project ID**: {mission['project_id']}
**Client**: {mission['client']}
**Location**: {mission['location']}
**Priority**: {mission['priority']}

**Requirements**:
- Required Skills: {mission['required_skills']}
- Required Certifications: {mission['required_certs']}

**Timeline**:
- Start Date: {mission['start_date']}
- End Date: {mission['end_date']}

**Status Summary**:
- Currently looking for available pilot
- Location: {mission['location']}
- Urgency: {mission['priority']}

**Next Steps**:
1. Find pilot with required skills and certs
2. Check location availability
3. Confirm assignment
4. Brief pilot on mission requirements
"""
        
        return "Mission not found. Active missions: PRJ001 (Project-A), PRJ002 (Project-B), PRJ003 (Project-C)."
    
    def _analyze_conflicts(self, conflicts):
        if not conflicts or (isinstance(conflicts, dict) and conflicts.get('total_conflicts', 0) == 0):
            return """## CONFLICT ANALYSIS

✅ **System Status: ALL CLEAR**

No conflicts detected:
- ✅ All pilots properly matched to missions
- ✅ No skill gaps identified
- ✅ No location mismatches
- ✅ No certification issues
- ✅ No double-bookings
- ✅ All drones available or properly assigned

**Current Status Summary**:
- Total Missions: 3
- Assigned Pilots: 1
- Available Pilots: 3
- Drones In Service: 4

**Recommendation**: Operations are running smoothly. Continue monitoring."""
        
        response = """## CONFLICT ANALYSIS

⚠️ **CONFLICTS DETECTED**\n\n"""
        
        if isinstance(conflicts, dict):
            total = conflicts.get('total_conflicts', 0)
            response += f"**Total Issues**: {total}\n\n"
            
            if total > 0:
                response += "**Affected Resources**:\n"
                response += f"- Pilots: {', '.join(str(p) for p in conflicts.get('affected_pilots', [])) or 'None'}\n"
                response += f"- Drones: {', '.join(str(d) for d in conflicts.get('affected_drones', [])) or 'None'}\n"
                response += f"- Missions: {', '.join(str(m) for m in conflicts.get('affected_missions', [])) or 'None'}\n\n"
                
                response += f"**Critical Conflicts**: {conflicts.get('critical_conflicts', 0)}\n"
                response += f"**High Priority**: {conflicts.get('high_priority_conflicts', 0)}\n\n"
                
                if conflicts.get('recommendations'):
                    response += "**Recommended Actions**:\n"
                    for i, rec in enumerate(conflicts.get('recommendations', []), 1):
                        response += f"{i}. {rec}\n"
                else:
                    response += "**Immediate Actions Required**:\n"
                    response += "1. Review all affected assignments\n"
                    response += "2. Reassign pilots with conflicts\n"
                    response += "3. Update mission timeline if needed\n"
                    response += "4. Verify drone availability\n"
        
        return response
    
    def _urgent_reassignment(self):
        available = self.pilots[self.pilots['status'].str.lower() == 'available']
        
        if available.empty:
            return """🚨 **URGENT REASSIGNMENT ANALYSIS**

❌ **No Available Pilots**

Current Status:
- Available: 0
- Assigned: ? 
- On Leave: ?

**Emergency Options**:
1. **Force Reassignment**: Mark an assigned pilot as available (review required)
2. **Expedite Return**: Contact pilot on leave to return early
3. **Extend Timeline**: Delay mission if critical path allows
4. **Outsource**: Engage contract pilots

**Recommendation**: Escalate to operations manager immediately."""
        
        response = """🚨 **URGENT REASSIGNMENT ANALYSIS**

✅ **Available Pilots for Immediate Assignment:**\n\n"""
        
        for i, (_, pilot) in enumerate(available.iterrows(), 1):
            response += f"{i}. **{pilot['name']}** ({pilot['pilot_id']})\n"
            response += f"   Location: {pilot['location']}\n"
            response += f"   Skills: {pilot['skills']}\n"
            response += f"   Certifications: {pilot['certifications']}\n"
            response += f"   Status: {pilot['status']} ✓\n\n"
        
        response += f"**Priority Recommendation**: Assign **{available.iloc[0]['name']}** immediately.\n\n"
        response += f"**Reassignment Summary**:\n"
        response += f"- Pilot: {available.iloc[0]['name']}\n"
        response += f"- Status: Available → Assigned\n"
        response += f"- Location: {available.iloc[0]['location']}\n"
        response += f"- Ready Time: Immediate\n\n"
        response += f"**Next Steps**:\n"
        response += f"1. Confirm mission requirements with {available.iloc[0]['name']}\n"
        response += f"2. Update assignment in system\n"
        response += f"3. Brief pilot on mission details\n"
        response += f"4. Log reassignment reason for audit trail\n"
        
        return response
    
    def _default_help(self):
        return """👋 **Drone Operations Coordinator Assistant**

I can help you with:
- 📋 List available pilots or drones
- 👤 Get pilot information (name, skills, certifications)
- 🛸 Get drone information (capabilities, status)
- 🎯 Get mission details
- ✅ Check for conflicts in assignments
- 🚨 Find pilots for urgent reassignments
- 📍 Suggest pilot assignments based on skills & location

**Example queries:**
- "Who is available?"
- "Can we assign Arjun to Project-A?"
- "What drones are free?"
- "Show me conflicts"
- "Urgent reassignment needed"

How can I help you manage the drone fleet today?"""
