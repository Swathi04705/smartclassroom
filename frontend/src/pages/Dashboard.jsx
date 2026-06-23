import { useState, useEffect } from "react";

function Dashboard() {
  const [sessionCode, setSessionCode] = useState("");
  const [studentCount, setStudentCount] = useState(0);
  const [students, setStudents] = useState([]);

  const [emotions, setEmotions] = useState({
  happy: 0,
  focused: 0,
  neutral: 0,
  bored: 0,
  confused: 0,
  frustrated: 0,
  surprised: 0,
});

  useEffect(() => {
    const loadData = () => {
      const savedCode =
        localStorage.getItem("sessionCode") || "";

      const joinedStudents =
        JSON.parse(localStorage.getItem("joinedStudents")) || [];

      setSessionCode(savedCode);
      setStudents(joinedStudents);
      setStudentCount(joinedStudents.length);

      fetch("http://127.0.0.1:5000/api/emotions")
  .then((res) => res.json())
  .then((data) => setEmotions(data))
  .catch((err) => console.log(err));
    };

    loadData();

    const interval = setInterval(loadData, 1000);

    return () => clearInterval(interval);
  }, []);

  const createSession = () => {
    const code = Math.random()
      .toString(36)
      .substring(2, 8)
      .toUpperCase();

    setSessionCode(code);

    localStorage.setItem("sessionCode", code);
  };

  const endSession = () => {
    localStorage.removeItem("sessionCode");
    localStorage.removeItem("joinedStudents");

    setSessionCode("");
    setStudentCount(0);
    setStudents([]);
  };

  return (
    <div className="min-h-screen bg-slate-100 p-8">
      <div className="max-w-7xl mx-auto">

        <h1 className="text-5xl font-bold text-slate-800 mb-3">
          🎓 Smart Classroom Dashboard
        </h1>

        <p className="text-slate-600 text-lg mb-8">
          Manage classroom sessions and monitor student participation.
        </p>

        <div className="flex gap-4 mb-8">
          <button
            onClick={createSession}
            className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-3 rounded-xl font-semibold shadow-lg"
          >
            Create Session
          </button>

          <button
            onClick={endSession}
            className="bg-red-600 hover:bg-red-700 text-white px-6 py-3 rounded-xl font-semibold shadow-lg"
          >
            End Session
          </button>
        </div>

        <div className="grid md:grid-cols-2 gap-6 mb-8">

          <div className="bg-white rounded-2xl shadow-lg p-6">
            <h3 className="text-gray-500 text-sm uppercase">
              Session Code
            </h3>

            <p className="text-5xl font-bold text-blue-600 mt-4">
              {sessionCode || "----"}
            </p>
          </div>

          <div className="bg-white rounded-2xl shadow-lg p-6">
            <h3 className="text-gray-500 text-sm uppercase">
              Students Joined
            </h3>

            <p className="text-5xl font-bold text-green-600 mt-4">
              {studentCount}
            </p>
          </div>

        </div>

        <div className="bg-white rounded-2xl shadow-lg p-6 mb-8">

          <h2 className="text-2xl font-bold mb-6">
            👨‍🎓 Students in Session
          </h2>

          <div className="grid md:grid-cols-2 gap-6">

            <div>
              <h3 className="font-semibold mb-4">
                Student List
              </h3>

              {students.length === 0 ? (
                <p className="text-gray-500">
                  No students joined yet.
                </p>
              ) : (
                <ul className="space-y-3">
                  {students.map((student, index) => (
                    <li
                      key={index}
                      className="bg-slate-50 border rounded-xl p-3"
                    >
                      👤 {student}
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div>
              <h3 className="font-semibold mb-4">
                Live Camera Feed
              </h3>

              <div className="h-72 bg-black rounded-xl flex items-center justify-center text-white text-lg">
                🎥 Camera Feed Placeholder
              </div>
            </div>

          </div>
        </div>

        <div className="bg-white rounded-2xl shadow-lg p-6">

          <h2 className="text-2xl font-bold mb-6">
            📊 Real-Time Emotion Analytics
          </h2>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">

            <div className="bg-green-100 p-4 rounded-xl">
              <h3 className="font-semibold text-green-700">
                😊 Happy
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.happy}
              </p>
            </div>

            <div className="bg-blue-100 p-4 rounded-xl">
              <h3 className="font-semibold text-blue-700">
                🎯 Focused
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.focused}
              </p>
            </div>

            <div className="bg-yellow-100 p-4 rounded-xl">
              <h3 className="font-semibold text-yellow-700">
                😐 Neutral
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.neutral}
              </p>
            </div>

            <div className="bg-red-100 p-4 rounded-xl">
              <h3 className="font-semibold text-red-700">
                😴 Bored
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.bored}
              </p>
            </div>

            <div className="bg-orange-100 p-4 rounded-xl">
              <h3 className="font-semibold text-orange-700">
                😕 Confused
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.confused}
              </p>
            </div>

            <div className="bg-pink-100 p-4 rounded-xl">
              <h3 className="font-semibold text-pink-700">
                😤 Frustrated
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.frustrated}
              </p>
            </div>

            <div className="bg-purple-100 p-4 rounded-xl">
              <h3 className="font-semibold text-purple-700">
                😲 Surprised
              </h3>
              <p className="text-4xl font-bold mt-2">
                {emotions.surprised}
              </p>
            </div>

            <div className="bg-cyan-100 p-4 rounded-xl">
              <h3 className="font-semibold text-cyan-700">
                😎 Engaged
              </h3>
              <p className="text-4xl font-bold mt-2">
                15
              </p>
            </div>

          </div>

        </div>

      </div>
    </div>
  );
}


export default Dashboard;
