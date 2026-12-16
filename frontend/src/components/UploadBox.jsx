import { useState } from "react";
import { uploadDataset } from "../services/datasetApi";
import DashboardCharts from "./DashboardCharts";
import InsightsDashboard from "./InsightsDashboard";

export default function UploadBox() {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");

  function handleFileChange(event) {
    const selected = event.target.files?.[0] || null;

    setFile(selected);
    setResult(null);
    setError("");
  }

  async function handleUpload() {
    if (!file) {
      setError("Please choose a CSV or Excel file.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = await uploadDataset(file);

      if (data.status !== "success") {
        throw new Error(
          data.message ||
            "The dataset could not be processed."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err.response?.data?.message ||
          err.response?.data?.detail ||
          err.message ||
          "Upload failed."
      );
    } finally {
      setLoading(false);
    }
  }

  const profile =
    result?.cleaned_profile || {};

  const issueAnalysis =
    result?.issue_analysis || {};

  const dashboard =
    result?.dashboard || {};

  const progress =
    dashboard.progress || {};

  const progressEntries =
    Object.entries(progress);

  const totalProgressItems =
    progressEntries.reduce(
      (total, [, item]) =>
        total + (item.total || 0),
      0
    );

  const completedProgressItems =
    progressEntries.reduce(
      (total, [, item]) =>
        total + (item.completed || 0),
      0
    );

  const overallProgress =
    totalProgressItems > 0
      ? Math.round(
          (completedProgressItems /
            totalProgressItems) *
            100
        )
      : 0;

  const categoryDistributions =
    dashboard.category_distributions || {};

  const categoryCount =
    Object.keys(
      categoryDistributions
    ).length;

  const numericColumns =
    Object.keys(
      dashboard.numeric_summary || {}
    ).length;

  const dateColumns =
    Object.keys(
      dashboard.date_summary || {}
    ).length;

  return (
    <section className="dashboard-page">

      {/* ==================================
          UPLOAD HEADER
      =================================== */}

      {!result && (
        <div className="upload-hero">

          <div>
            <span className="eyebrow">
              DATAPILOT AI
            </span>

            <h1>
              Turn your data into
              decisions.
            </h1>

            <p>
              Upload an Excel or CSV file
              and DataPilot will
              automatically understand,
              analyze and visualize it.
            </p>
          </div>


          <div className="upload-card">

            <h2>
              Upload your dataset
            </h2>

            <p>
              CSV, XLSX or XLS ·
              Maximum 20 MB
            </p>

            <input
              type="file"
              accept=".csv,.xlsx,.xls"
              onChange={
                handleFileChange
              }
            />

            {file && (
              <div className="selected-file">
                <span>
                  📄
                </span>

                <div>
                  <strong>
                    {file.name}
                  </strong>

                  <small>
                    Ready to analyze
                  </small>
                </div>
              </div>
            )}

            <button
              className="primary-button"
              onClick={handleUpload}
              disabled={
                !file || loading
              }
            >
              {loading
                ? "Analyzing..."
                : "Analyze dataset →"}
            </button>

            {error && (
              <p className="error">
                {error}
              </p>
            )}

          </div>

        </div>
      )}


      {/* ==================================
          DASHBOARD
      =================================== */}

      {result && (

        <div className="dashboard-wrapper">

          {/* HEADER */}

          <div className="dashboard-header">

            <div>

              <span className="eyebrow">
                DATAPILOT AI
              </span>

              <h1>
                {result.filename}
              </h1>

              <p>
                Automatically generated
                data intelligence dashboard
              </p>

            </div>

            <button
              className="secondary-button"
              onClick={() => {
                setResult(null);
                setFile(null);
              }}
            >
              ← Upload another
            </button>

            <button
              className="secondary-button"
              onClick={() => window.print()}
            >
              ⬇ Save as PDF
            </button>

          </div>


          {/* ==================================
              KPI CARDS
          =================================== */}

          <div className="kpi-grid">

            <div className="kpi-card">

              <span className="kpi-label">
                TOTAL RECORDS
              </span>

              <strong>
                {profile.rows ?? 0}
              </strong>

              <small>
                Dataset rows
              </small>

            </div>


            <div className="kpi-card">

              <span className="kpi-label">
                DATA FIELDS
              </span>

              <strong>
                {profile.columns ?? 0}
              </strong>

              <small>
                Columns analyzed
              </small>

            </div>


            {progressEntries.length > 0 && (
            <div className="kpi-card">

              <span className="kpi-label">
                COMPLETION
              </span>

              <strong>
                {overallProgress}%
              </strong>

              <small>
                Overall progress
              </small>

            </div>
            )}


            <div className="kpi-card">

              <span className="kpi-label">
                MISSING VALUES
              </span>

              <strong>
                {dashboard.missing_values ?? 0}
              </strong>

              <small>
                Data quality indicator
              </small>

            </div>

          </div>


          {/* ==================================
              INSIGHT SUMMARY
          =================================== */}

          <div className="insight-strip">

            <div>
              <span>
                📊 Categories
              </span>

              <strong>
                {categoryCount}
              </strong>
            </div>

            <div>
              <span>
                🔢 Numeric fields
              </span>

              <strong>
                {numericColumns}
              </strong>
            </div>

            <div>
              <span>
                📅 Date fields
              </span>

              <strong>
                {dateColumns}
              </strong>
            </div>

            <div>
              <span>
                ⚠️ Issues
              </span>

              <strong>
                {issueAnalysis.total_issue_records ??
                  0}
              </strong>
            </div>

          </div>


          <InsightsDashboard
            insights={result.insights}
            rows={result.data?.rows || []}
          />


          {/* ==================================
              VISUAL ANALYSIS
          =================================== */}

          <DashboardCharts
            dashboard={dashboard}
            issueAnalysis={
              issueAnalysis
            }
          />


          {/* ==================================
              PROGRESS BREAKDOWN
          =================================== */}

          {progressEntries.length > 0 && (

            <section className="dashboard-section">

              <div className="section-heading">

                <div>
                  <span className="eyebrow">
                    BREAKDOWN
                  </span>

                  <h2>
                    Progress Details
                  </h2>
                </div>

              </div>


              <div className="progress-grid">

                {progressEntries.map(
                  ([name, data]) => (

                    <div
                      className="progress-card"
                      key={name}
                    >

                      <div className="progress-top">

                        <strong>
                          {name}
                        </strong>

                        <span>
                          {
                            data.completion_percentage
                          }%
                        </span>

                      </div>

                      <div className="progress-bar">

                        <div
                          className="progress-fill"
                          style={{
                            width: `${Math.min(
                              data.completion_percentage,
                              100
                            )}%`,
                          }}
                        />

                      </div>

                      <div className="progress-meta">

                        <span>
                          {data.completed} completed
                        </span>

                        <span>
                          {data.pending} pending
                        </span>

                      </div>

                    </div>

                  )
                )}

              </div>

            </section>

          )}


          {/* ==================================
              DATA QUALITY
          =================================== */}

          <section className="dashboard-section">

            <div className="section-heading">

              <div>

                <span className="eyebrow">
                  DATA QUALITY
                </span>

                <h2>
                  Dataset Health
                </h2>

              </div>

            </div>


            <div className="quality-grid">

              <div className="quality-card">

                <span>
                  Missing values
                </span>

                <strong>
                  {dashboard.missing_values ??
                    0}
                </strong>

              </div>


              <div className="quality-card">

                <span>
                  Duplicate rows
                </span>

                <strong>
                  {dashboard.duplicate_rows ??
                    0}
                </strong>

              </div>


              <div className="quality-card">

                <span>
                  Data fields
                </span>

                <strong>
                  {profile.columns ?? 0}
                </strong>

              </div>


              <div className="quality-card">

                <span>
                  Records
                </span>

                <strong>
                  {profile.rows ?? 0}
                </strong>

              </div>

            </div>

          </section>

        </div>
      )}

    </section>
  );
}