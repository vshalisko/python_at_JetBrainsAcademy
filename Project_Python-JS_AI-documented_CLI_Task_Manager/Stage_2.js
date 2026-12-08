const fs = require("fs");

const VALID_DAYS = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
  "General",
];

class TaskManager {
  constructor() {
    this.tasks = this.defaultStructure();
  }

  defaultStructure() {
    const structure = {};
    for (const day of VALID_DAYS) {
      structure[day] = [];
    }
    return structure;
  }

  saveTasks(filename = "tasks.json") {
    const target = filename && filename.trim() ? filename.trim() : "tasks.json";
    fs.writeFileSync(target, JSON.stringify(this.tasks, null, 2), "utf-8");
    return target;
  }

  loadTasks(filename = "tasks.json") {
    const target = filename && filename.trim() ? filename.trim() : "tasks.json";
    if (!fs.existsSync(target)) {
      throw new Error(`File '${target}' not found.`);
    }

    const rawData = fs.readFileSync(target, "utf-8");
    const parsed = JSON.parse(rawData);

    if (typeof parsed !== "object" || parsed === null || Array.isArray(parsed)) {
      throw new Error("Invalid task file format.");
    }

    const loaded = this.defaultStructure();
    for (const day of VALID_DAYS) {
      if (Array.isArray(parsed[day])) {
        loaded[day] = parsed[day].map((item) => ({
          task: item.task,
          status: item.status || "Pending",
        }));
      }
    }

    this.tasks = loaded;
    return target;
  }
}

module.exports = { TaskManager, VALID_DAYS };
