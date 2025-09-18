# Data Cleaner - Automated Data Preprocessing Tool

A comprehensive Python tool for automated data cleaning and preprocessing of CSV datasets. This tool handles common data quality issues including missing values, duplicates, outliers, and column standardization.

## 🚀 Features

- **Smart Missing Value Handling**: Automatically detects and fills missing values using appropriate strategies
- **Duplicate Detection & Removal**: Identifies and removes duplicate rows
- **Column Standardization**: Standardizes column names and converts data types
- **Outlier Detection**: Uses IQR or Z-score methods to identify outliers
- **Comprehensive Reporting**: Generates detailed reports of all cleaning operations
- **Flexible Configuration**: Customizable cleaning strategies and parameters
- **Batch Processing**: Can handle multiple CSV files in a directory

## 📋 Requirements

```python
pandas
numpy
```

## 🛠️ Installation

1. Clone or download the script
2. Install required dependencies:
```bash
pip install pandas numpy
```

## 🎯 Quick Start

### Basic Usage

```python
from data_cleaner import DataCleaner

# Initialize the cleaner
cleaner = DataCleaner()

# Clean your dataset with default settings
cleaner.clean_dataset('your_data.csv')
```

### Interactive Mode

Run the script directly to interactively select and clean CSV files:

```bash
python data_cleaner.py
```

The script will:
1. Scan for CSV files in the current directory
2. Let you choose which file to clean
3. Apply automated cleaning with default settings
4. Generate cleaned data and detailed report

## 📊 Data Quality Issues Handled

### 1. Missing Values
- **Categorical Data**: Fills with mode or 'Unknown'
- **Numerical Data**: Fills with median values
- **DateTime Data**: Forward fills missing dates
- **Alternative**: Option to drop rows with missing values

### 2. Duplicate Rows
- Identifies and removes exact duplicate records
- Tracks count of duplicates removed

### 3. Column Standardization
- Converts column names to lowercase with underscores
- Removes special characters and extra spaces
- Attempts to convert string numbers to numeric types
- Handles common formatting (commas, dollar signs, percentages)

### 4. Outlier Detection
- **IQR Method**: Uses Interquartile Range (default)
- **Z-Score Method**: Uses standard deviation
- Flags outliers without removing them
- Adds `outlier_flag` column to identify outlier records

## 🔧 Advanced Configuration

### Custom Cleaning Parameters

```python
cleaner = DataCleaner()

cleaner.clean_dataset(
    file_path='data.csv',
    missing_strategy='smart',      # or 'drop'
    outlier_method='iqr',          # or 'zscore'
    outlier_threshold=1.5,         # sensitivity threshold
    output_prefix='my_cleaned_data'
)
```

### Individual Operations

```python
cleaner = DataCleaner()
cleaner.load_data('data.csv')

# Run specific cleaning operations
cleaner.analyze_missing_values()
cleaner.handle_missing_values(strategy='smart')
cleaner.remove_duplicates()
cleaner.standardize_columns()
cleaner.detect_outliers(method='iqr', threshold=1.5)

# Generate and save results
cleaner.save_results('custom_output')
```

## 📈 Configuration Options

| Parameter | Options | Description |
|-----------|---------|-------------|
| `missing_strategy` | `'smart'`, `'drop'` | How to handle missing values |
| `outlier_method` | `'iqr'`, `'zscore'` | Outlier detection algorithm |
| `outlier_threshold` | Float (default: 1.5) | Sensitivity for outlier detection |
| `output_prefix` | String | Prefix for output files |

### Missing Value Strategies

- **`smart`**: Automatically selects appropriate filling method based on data type
- **`drop`**: Removes rows containing missing values

### Outlier Detection Methods

- **`iqr`**: Uses Interquartile Range (Q3 - Q1) × threshold
- **`zscore`**: Uses standard deviations from mean

## 📋 Output Files

The tool generates two output files:

### 1. Cleaned Dataset (`*_cleaned.csv`)
- Processed dataset with all cleaning operations applied
- Maintains original data structure with improvements
- May include additional columns like `outlier_flag`

### 2. Cleaning Report (`*_cleaned_report.txt`)
Comprehensive report including:
- Dataset overview and size changes
- Missing value analysis and handling
- Duplicate removal statistics
- Column standardization details
- Outlier detection results
- Data type summary
- Processing timestamp

## 📊 Sample Report Output

```
==========================================================
         DATA CLEANING & PREPROCESSING REPORT
==========================================================
Processing Date: 2024-01-15 14:30:22

DATASET OVERVIEW:
  * Original Shape: 1050 rows x 7 columns
  * Final Shape: 1000 rows x 8 columns
  * Rows Dropped: 50
  * Data Reduction: 4.76%

MISSING VALUES HANDLED:
  * Columns with missing values: 4
    - age: 100 missing (9.52%)
    - customer_name: 150 missing (14.29%)
    - annual_income: 200 missing (19.05%)

DUPLICATES:
  * Duplicate rows removed: 20

OUTLIERS DETECTED:
  * Columns with outliers: 2
  * Total outlier records: 66
    - age: 48 outliers (4.8%)
    - order_total: 50 outliers (5.0%)
```

## 🎯 Use Cases

- **Data Science Projects**: Prepare datasets for analysis and modeling
- **Business Intelligence**: Clean data before importing into BI tools
- **Data Migration**: Standardize data formats during system migrations
- **Quality Assurance**: Identify and document data quality issues
- **Preprocessing Pipeline**: Integrate into automated data workflows

## ⚠️ Important Notes

1. **Backup Original Data**: The tool modifies data - always keep backups
2. **Review Results**: Check the cleaning report before using cleaned data
3. **Outlier Handling**: Outliers are flagged but not removed - review manually
4. **Data Types**: Automatic type conversion may need manual verification
5. **Large Datasets**: Memory usage scales with dataset size

## 🛠️ Customization

The `DataCleaner` class is designed to be extensible:

```python
class CustomDataCleaner(DataCleaner):
    def custom_cleaning_step(self):
        """Add your custom cleaning logic here"""
        pass
    
    def clean_dataset(self, file_path, **kwargs):
        """Override to add custom steps"""
        super().clean_dataset(file_path, **kwargs)
        self.custom_cleaning_step()
```

## 📝 Example Workflow

```python
# 1. Initialize
cleaner = DataCleaner()

# 2. Load and analyze
cleaner.load_data('messy_data.csv')
missing_info = cleaner.analyze_missing_values()

# 3. Clean data
cleaner.handle_missing_values(strategy='smart')
cleaner.remove_duplicates()
cleaner.standardize_columns()
cleaner.detect_outliers(method='iqr')

# 4. Generate results
report = cleaner.generate_report()
print(report)
cleaner.save_results('production_ready_data')
```

## 🤝 Contributing

Feel free to extend this tool with additional cleaning methods:
- Add new missing value strategies
- Implement additional outlier detection methods
- Add data validation rules
- Enhance reporting capabilities

## 📄 License

This tool is provided as-is for educational and commercial use. Modify and distribute as needed.

---

**Happy Data Cleaning! 🧹✨**