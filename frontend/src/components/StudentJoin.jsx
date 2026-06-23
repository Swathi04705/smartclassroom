import { useState } from "react";

function StudentJoin() {
  const [name, setName] = useState("");
  const [sessionCode, setSessionCode] = useState("");

const handleJoin = () => {
  const storedCode = localStorage.getItem("sessionCode");

  if (sessionCode === storedCode) {

    const existingStudents =
      JSON.parse(localStorage.getItem("joinedStudents")) || [];

    existingStudents.push(name);

    localStorage.setItem(
      "joinedStudents",
      JSON.stringify(existingStudents)
    );

    alert(`Welcome ${name}!`);

  } else {
    alert("Invalid Session Code");
  }
};

  return (
    <div className="bg-white p-8 rounded-xl shadow-lg w-96">
      <h1 className="text-3xl font-bold text-center text-green-600 mb-6">
        👨‍🎓 Student Join
      </h1>

      <input
        type="text"
        placeholder="Enter Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
        className="w-full border p-3 rounded-lg mb-4"
      />

      <input
        type="text"
        placeholder="Session Code"
        value={sessionCode}
        onChange={(e) => setSessionCode(e.target.value)}
        className="w-full border p-3 rounded-lg mb-4"
      />

      <button
        onClick={handleJoin}
        className="w-full bg-green-600 text-white p-3 rounded-lg hover:bg-green-700"
      >
        Join Session
      </button>
    </div>
  );
}

export default StudentJoin;