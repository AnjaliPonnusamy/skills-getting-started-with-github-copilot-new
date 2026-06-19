"""
Backend tests for Mergington High School Activities API

Tests cover all three main endpoints:
- GET /activities: Retrieve all activities
- POST /activities/{activity_name}/signup: Register for an activity
- DELETE /activities/{activity_name}/unregister: Unregister from an activity

Each test follows the AAA (Arrange-Act-Assert) pattern for clarity.
"""

import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint"""
    
    def test_get_activities_returns_all_activities(self, client):
        """
        Arrange: Client is ready
        Act: Request all activities
        Assert: Returns 200 with all activities
        """
        # Arrange
        expected_activities = [
            "Chess Club",
            "Programming Class",
            "Gym Class",
            "Basketball Team",
            "Swimming Club",
            "Art Studio",
            "Drama Club",
            "Debate Team",
            "Science Club"
        ]
        
        # Act
        response = client.get("/activities")
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 9
        for activity_name in expected_activities:
            assert activity_name in data
    
    def test_get_activities_returns_activity_details(self, client):
        """
        Arrange: Client is ready
        Act: Request all activities
        Assert: Each activity has required fields
        """
        # Arrange
        required_fields = ["description", "schedule", "max_participants", "participants"]
        
        # Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert
        for activity_name, activity_details in data.items():
            for field in required_fields:
                assert field in activity_details, f"{activity_name} missing {field}"
            
            # Verify data types
            assert isinstance(activity_details["description"], str)
            assert isinstance(activity_details["schedule"], str)
            assert isinstance(activity_details["max_participants"], int)
            assert isinstance(activity_details["participants"], list)
    
    def test_get_activities_shows_initial_participants(self, client):
        """
        Arrange: Activities with initial participants
        Act: Request all activities
        Assert: Participants are correctly listed
        """
        # Arrange & Act
        response = client.get("/activities")
        data = response.json()
        
        # Assert
        chess_club = data["Chess Club"]
        assert "michael@mergington.edu" in chess_club["participants"]
        assert "daniel@mergington.edu" in chess_club["participants"]
        
        programming = data["Programming Class"]
        assert "emma@mergington.edu" in programming["participants"]
        assert "sophia@mergington.edu" in programming["participants"]


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint"""
    
    def test_signup_new_participant_success(self, client):
        """
        Arrange: Activity with available spots
        Act: Sign up a new participant
        Assert: Returns 200 and adds participant to list
        """
        # Arrange
        activity_name = "Basketball Team"
        email = "alex@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        
        # Verify participant was added
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]
    
    def test_signup_duplicate_participant_returns_error(self, client):
        """
        Arrange: Participant already signed up
        Act: Try to sign up the same participant again
        Assert: Returns 400 error
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"  # Already in Chess Club
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "already signed up" in data["detail"].lower()
    
    def test_signup_nonexistent_activity_returns_error(self, client):
        """
        Arrange: Activity does not exist
        Act: Try to sign up for non-existent activity
        Assert: Returns 404 error
        """
        # Arrange
        activity_name = "Fake Activity"
        email = "student@mergington.edu"
        
        # Act
        response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_signup_multiple_different_activities(self, client):
        """
        Arrange: Student not in any activities
        Act: Sign up for multiple different activities
        Assert: Student appears in all activities
        """
        # Arrange
        email = "new_student@mergington.edu"
        activities_to_join = ["Basketball Team", "Swimming Club", "Art Studio"]
        
        # Act
        for activity_name in activities_to_join:
            response = client.post(
                f"/activities/{activity_name}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Assert
        activities_response = client.get("/activities")
        activities = activities_response.json()
        
        for activity_name in activities_to_join:
            assert email in activities[activity_name]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint"""
    
    def test_unregister_participant_success(self, client):
        """
        Arrange: Participant is registered for activity
        Act: Unregister the participant
        Assert: Returns 200 and removes participant from list
        """
        # Arrange
        activity_name = "Chess Club"
        email = "michael@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert email in data["message"]
        
        # Verify participant was removed
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email not in activities[activity_name]["participants"]
    
    def test_unregister_nonparticipant_returns_error(self, client):
        """
        Arrange: Participant is NOT registered for activity
        Act: Try to unregister someone who never joined
        Assert: Returns 400 error
        """
        # Arrange
        activity_name = "Basketball Team"  # Empty activity
        email = "not_registered@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 400
        data = response.json()
        assert "not registered" in data["detail"].lower()
    
    def test_unregister_from_nonexistent_activity_returns_error(self, client):
        """
        Arrange: Activity does not exist
        Act: Try to unregister from non-existent activity
        Assert: Returns 404 error
        """
        # Arrange
        activity_name = "Fake Activity"
        email = "student@mergington.edu"
        
        # Act
        response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert
        assert response.status_code == 404
        data = response.json()
        assert "not found" in data["detail"].lower()
    
    def test_unregister_then_rejoin_success(self, client):
        """
        Arrange: Participant registered then unregistered
        Act: Sign up again for the same activity
        Assert: Participant can rejoin successfully
        """
        # Arrange
        activity_name = "Basketball Team"
        email = "rejoining_student@mergington.edu"
        
        # Act 1: Sign up
        response1 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        assert response1.status_code == 200
        
        # Act 2: Unregister
        response2 = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        assert response2.status_code == 200
        
        # Act 3: Sign up again
        response3 = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert
        assert response3.status_code == 200
        
        # Verify participant is back in the list
        activities_response = client.get("/activities")
        activities = activities_response.json()
        assert email in activities[activity_name]["participants"]


class TestIntegrationScenarios:
    """Integration tests combining multiple operations"""
    
    def test_full_lifecycle_signup_and_unregister(self, client):
        """
        Arrange: Student wants to try an activity
        Act: Sign up, view activities, then unregister
        Assert: All operations succeed and state is correct
        """
        # Arrange
        activity_name = "Swimming Club"
        email = "lifecycle_student@mergington.edu"
        
        # Act 1: Get initial state
        activities_1 = client.get("/activities").json()
        initial_count = len(activities_1[activity_name]["participants"])
        
        # Act 2: Sign up
        signup_response = client.post(
            f"/activities/{activity_name}/signup",
            params={"email": email}
        )
        
        # Assert signup worked
        assert signup_response.status_code == 200
        
        # Act 3: Get updated state
        activities_2 = client.get("/activities").json()
        after_signup_count = len(activities_2[activity_name]["participants"])
        
        # Assert participant was added
        assert after_signup_count == initial_count + 1
        assert email in activities_2[activity_name]["participants"]
        
        # Act 4: Unregister
        unregister_response = client.delete(
            f"/activities/{activity_name}/unregister",
            params={"email": email}
        )
        
        # Assert unregister worked
        assert unregister_response.status_code == 200
        
        # Act 5: Get final state
        activities_3 = client.get("/activities").json()
        final_count = len(activities_3[activity_name]["participants"])
        
        # Assert we're back to initial count
        assert final_count == initial_count
        assert email not in activities_3[activity_name]["participants"]
    
    def test_concurrent_signups_work_independently(self, client):
        """
        Arrange: Multiple students want to join different activities
        Act: Each signs up for different activities
        Assert: All students are correctly registered
        """
        # Arrange
        signups = [
            ("student1@mergington.edu", "Basketball Team"),
            ("student2@mergington.edu", "Swimming Club"),
            ("student3@mergington.edu", "Art Studio"),
            ("student4@mergington.edu", "Drama Club"),
        ]
        
        # Act
        for email, activity in signups:
            response = client.post(
                f"/activities/{activity}/signup",
                params={"email": email}
            )
            assert response.status_code == 200
        
        # Assert
        activities = client.get("/activities").json()
        for email, activity in signups:
            assert email in activities[activity]["participants"]
