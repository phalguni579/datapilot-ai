import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";


export default function DashboardCharts({
  dashboard,
}) {

  const progress =
    dashboard?.progress || {};

  const dateSummary =
    dashboard?.date_summary || {};


  /* =====================================================
     PROGRESS
     ===================================================== */

  const progressData =
    Object.entries(progress).map(
      ([name, data]) => ({
        name:
          name.charAt(0).toUpperCase() +
          name.slice(1),

        completed:
          data.completed || 0,

        pending:
          data.pending || 0,
      })
    );


  const totalCompleted =
    progressData.reduce(
      (sum, item) =>
        sum + item.completed,
      0
    );

  const totalPending =
    progressData.reduce(
      (sum, item) =>
        sum + item.pending,
      0
    );

  const total =
    totalCompleted +
    totalPending;

  const completion =
    total > 0
      ? Math.round(
          (totalCompleted / total) *
            100
        )
      : 0;


  /* =====================================================
     PENDING
     ===================================================== */

  const pendingData =
    progressData
      .filter(
        (item) =>
          item.pending > 0
      )
      .sort(
        (a, b) =>
          b.pending -
          a.pending
      );


  /* =====================================================
     DATE
     ===================================================== */

  const dateEntries =
    Object.entries(
      dateSummary
    );


  function formatDate(value) {

    if (!value) {
      return "";
    }

    const date =
      new Date(value);

    if (
      Number.isNaN(
        date.getTime()
      )
    ) {
      return value;
    }

    return date.toLocaleDateString(
      "en-IN",
      {
        day: "numeric",
        month: "short",
      }
    );
  }


  return (
    <div className="dashboard-charts">


      {/* =================================================
          ROW 1 — PROGRESS + COMPLETION
         ================================================= */}

      <div className="dashboard-chart-row">


        {/* PROGRESS */}

        {progressData.length > 0 && (

          <div className="chart-card">

            <div className="chart-header">

              <div>
                <h3>
                  Progress Overview
                </h3>

                <p>
                  Completed vs pending work
                </p>
              </div>

              <strong className="chart-percent">
                {completion}%
              </strong>

            </div>


            <div className="compact-chart">

              <ResponsiveContainer
                width="100%"
                height={260}
              >

                <BarChart
                  data={progressData}
                  margin={{
                    top: 10,
                    right: 10,
                    left: -15,
                    bottom: 5,
                  }}
                  barGap={8}
                >

                  <CartesianGrid
                    vertical={false}
                    stroke="#edf0f5"
                  />

                  <XAxis
                    dataKey="name"
                    tickLine={false}
                    axisLine={false}
                    tick={{
                      fontSize: 11,
                    }}
                  />

                  <YAxis
                    allowDecimals={false}
                    tickLine={false}
                    axisLine={false}
                    tick={{
                      fontSize: 10,
                    }}
                  />

                  <Tooltip />

                  <Bar
                    dataKey="completed"
                    name="Completed"
                    fill="#6366f1"
                    radius={[
                      5,
                      5,
                      0,
                      0,
                    ]}
                    barSize={22}
                  />

                  <Bar
                    dataKey="pending"
                    name="Pending"
                    fill="#e7eaf0"
                    radius={[
                      5,
                      5,
                      0,
                      0,
                    ]}
                    barSize={22}
                  />

                </BarChart>

              </ResponsiveContainer>

            </div>

          </div>

        )}


        {/* COMPLETION */}

        <div className="chart-card">

          <div className="chart-header">

            <div>
              <h3>
                Overall Completion
              </h3>

              <p>
                Current dataset progress
              </p>
            </div>

          </div>


          <div className="completion-layout">

            <div
              className="completion-ring"
              style={{
                background: `conic-gradient(
                  #6366f1 ${completion * 3.6}deg,
                  #e9ecf2 ${completion * 3.6}deg
                )`,
              }}
            >

              <div className="completion-inner">

                <strong>
                  {completion}%
                </strong>

                <span>
                  complete
                </span>

              </div>

            </div>


            <div className="completion-numbers">

              <div>
                <span>
                  Completed
                </span>

                <strong>
                  {totalCompleted}
                </strong>
              </div>

              <div>
                <span>
                  Remaining
                </span>

                <strong>
                  {totalPending}
                </strong>
              </div>

            </div>

          </div>

        </div>

      </div>


      {/* =================================================
          ROW 2 — PENDING + DEADLINES
         ================================================= */}

      <div className="dashboard-chart-row">


        {/* PENDING ACTIVITIES */}

        {pendingData.length > 0 && (

          <div className="chart-card">

            <div className="chart-header">

              <div>
                <h3>
                  Pending Activities
                </h3>

                <p>
                  Work requiring attention
                </p>
              </div>

            </div>


            <div className="pending-list">

              {pendingData.map(
                (item) => (

                  <div
                    className="pending-item"
                    key={item.name}
                  >

                    <div className="pending-label">

                      <span>
                        {item.name}
                      </span>

                      <strong>
                        {item.pending}
                      </strong>

                    </div>


                    <div className="pending-track">

                      <div
                        className="pending-progress"
                        style={{
                          width: `${
                            totalPending
                              ? (
                                  item.pending /
                                  totalPending
                                ) * 100
                              : 0
                          }%`,
                        }}
                      />

                    </div>

                  </div>

                )
              )}

            </div>

          </div>

        )}


        {/* DEADLINES */}

        {dateEntries.length > 0 && (

          <div className="chart-card">

            <div className="chart-header">

              <div>
                <h3>
                  Timeline
                </h3>

                <p>
                  Date coverage in your dataset
                </p>
              </div>

            </div>


            <div className="timeline-list">

              {dateEntries.map(
                ([name, data]) => (

                  <div
                    className="timeline-summary"
                    key={name}
                  >

                    <div className="timeline-icon">
                      📅
                    </div>

                    <div className="timeline-info">

                      <strong>
                        {name}
                      </strong>

                      <span>
                        {formatDate(
                          data.earliest
                        )}

                        {data.latest &&
                          data.latest !==
                            data.earliest &&
                          ` → ${formatDate(
                            data.latest
                          )}`}
                      </span>

                    </div>

                    <strong className="timeline-count">
                      {data.count}
                    </strong>

                  </div>

                )
              )}

            </div>

          </div>

        )}

      </div>


    </div>
  );
}