import React from "react";
import { getUser } from "../auth";

export default function Dashboard() {
  const user = getUser();
  return (
    <div>
      <h1>Dashboard</h1>
      <p>Welcome{user ? `, ${user.first_name || user.email}` : ""}.</p>
      <p>Use the navigation to view Students and other resources.</p>
    </div>
  );
}