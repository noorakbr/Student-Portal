import os
import tempfile
import unittest

# Use an isolated database; no real records are accessed.
temp_dir = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + os.path.join(temp_dir.name, "test.db")
from app import app, engine


class StudentPortalTests(unittest.TestCase):
    def test_student_enrollment_marks_and_delete(self):
        with app.test_client() as client:
            student = {"roll_no": "TEST-001", "name": "Demo Student", "email": "demo@example.com", "semester": "5"}
            added = client.post("/api/students", json=student)
            self.assertEqual(added.status_code, 201)
            sid = added.get_json()["id"]
            self.assertEqual(client.post("/api/students", json=student).status_code, 409)
            courses = client.get("/api/courses").get_json()
            course_id = courses[0]["id"]
            url = f"/api/students/{sid}/enrollments"
            self.assertEqual(client.post(url, json={"course_id": course_id}).status_code, 201)
            self.assertEqual(client.post(url, json={"course_id": course_id}).status_code, 409)
            enrollment = client.get(url).get_json()[0]["id"]
            self.assertEqual(client.patch(f"/api/enrollments/{enrollment}", json={"marks": 85}).status_code, 204)
            self.assertEqual(client.get(url).get_json()[0]["marks"], 85)
            self.assertEqual(client.patch(f"/api/enrollments/{enrollment}", json={"marks": True}).status_code, 400)
            self.assertEqual(client.delete(f"/api/students/{sid}").status_code, 204)
            self.assertEqual(client.get(url).get_json(), [])

    def test_malformed_inputs(self):
        with app.test_client() as client:
            for value in ([], {"roll_no": "T", "name": "Test", "email": "bad", "semester": 5},
                          {"roll_no": "T", "name": "Test", "email": "t@example.com", "semester": 9},
                          {"roll_no": "T", "name": "Test", "email": "t@example.com", "semester": "fifth"}):
                self.assertEqual(client.post("/api/students", json=value).status_code, 400)
            self.assertEqual(client.post("/api/students/999/enrollments", json={"course_id": "x"}).status_code, 400)


if __name__ == "__main__":
    try:
        unittest.main()
    finally:
        engine.dispose()
        temp_dir.cleanup()
