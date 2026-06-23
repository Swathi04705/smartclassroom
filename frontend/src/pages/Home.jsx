import { Link } from "react-router-dom";

function Home() {
  return (
    <div className="min-h-screen bg-gray-100 flex flex-col items-center justify-center">
      <h1 className="text-5xl font-bold mb-10 text-blue-600">
        🎓 Smart Classroom
      </h1>

      <div className="flex gap-6">
        <Link to="/teacher">
          <button className="bg-blue-600 text-white px-6 py-3 rounded-lg">
            Teacher Login
          </button>
        </Link>

        <Link to="/student">
          <button className="bg-green-600 text-white px-6 py-3 rounded-lg">
            Student Join
          </button>
        </Link>
      </div>
    </div>
  );
}

export default Home;