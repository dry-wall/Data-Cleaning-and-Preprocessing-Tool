import pandas as pd
import numpy as np
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataCleaner:
    def __init__(self):
        self.original_shape = None
        self.cleaned_shape = None
        self.report = {
            'missing_values': {},
            'duplicates_removed': 0,
            'outliers_flagged': {},
            'columns_standardized': [],
            'dropped_rows': 0,
            'processing_summary': []
        }
    
    def load_data(self, file_path):
        """Load CSV data and store original shape."""
        try:
            self.data = pd.read_csv(file_path)
            self.original_shape = self.data.shape
            print(f"[+] Data loaded successfully: {self.original_shape[0]} rows, {self.original_shape[1]} columns")
            return True
        except Exception as e:
            print(f"[-] Error loading data: {str(e)}")
            return False
    
    def analyze_missing_values(self):
        """Analyze missing values in the dataset."""
        missing_info = {}
        for column in self.data.columns:
            missing_count = self.data[column].isnull().sum()
            if missing_count > 0:
                missing_percentage = (missing_count / len(self.data)) * 100
                missing_info[column] = {
                    'count': missing_count,
                    'percentage': round(missing_percentage, 2)
                }
        
        self.report['missing_values'] = missing_info
        return missing_info
    
    def handle_missing_values(self, strategy='smart'):
        """Handle missing values using different strategies."""
        print("\n[INFO] Handling Missing Values...")
        
        for column in self.data.columns:
            missing_count = self.data[column].isnull().sum()
            if missing_count == 0:
                continue
            
            column_type = self.data[column].dtype
            
            if strategy == 'smart':
                if column_type in ['object', 'string']:
                    # For categorical data, use mode or 'Unknown'
                    mode_val = self.data[column].mode()
                    if len(mode_val) > 0:
                        self.data[column].fillna(mode_val[0], inplace=True)
                    else:
                        self.data[column].fillna('Unknown', inplace=True)
                    print(f"   - {column}: Filled {missing_count} missing values with mode/Unknown")
                
                elif column_type in ['int64', 'float64']:
                    # For numeric data, use median
                    median_val = self.data[column].median()
                    self.data[column].fillna(median_val, inplace=True)
                    print(f"   - {column}: Filled {missing_count} missing values with median ({median_val})")
                
                elif 'datetime' in str(column_type):
                    # For datetime, forward fill (using updated method)
                    self.data[column].fillna(method='ffill', inplace=True)
                    print(f"   - {column}: Forward filled {missing_count} missing datetime values")
            
            elif strategy == 'drop':
                # Drop rows with missing values in this column
                rows_before = len(self.data)
                self.data.dropna(subset=[column], inplace=True)
                rows_dropped = rows_before - len(self.data)
                print(f"   - {column}: Dropped {rows_dropped} rows with missing values")
    
    def remove_duplicates(self):
        """Remove duplicate rows from the dataset."""
        print("\n[INFO] Removing Duplicates...")
        
        initial_count = len(self.data)
        self.data.drop_duplicates(inplace=True)
        duplicates_removed = initial_count - len(self.data)
        
        self.report['duplicates_removed'] = duplicates_removed
        print(f"   - Removed {duplicates_removed} duplicate rows")
        
        return duplicates_removed
    
    def standardize_columns(self):
        """Standardize column names and formats."""
        print("\n[INFO] Standardizing Columns...")
        
        # Store original column names
        original_columns = self.data.columns.tolist()
        
        # Standardize column names: lowercase, replace spaces with underscores
        new_columns = []
        for col in self.data.columns:
            new_col = col.lower().strip().replace(' ', '_').replace('-', '_')
            # Remove special characters except underscores
            new_col = ''.join(c if c.isalnum() or c == '_' else '' for c in new_col)
            # Remove multiple consecutive underscores
            while '__' in new_col:
                new_col = new_col.replace('__', '_')
            new_col = new_col.strip('_')
            new_columns.append(new_col)
        
        self.data.columns = new_columns
        
        # Track standardized columns
        standardized = [(orig, new) for orig, new in zip(original_columns, new_columns) if orig != new]
        self.report['columns_standardized'] = standardized
        
        if standardized:
            print("   - Column names standardized:")
            for orig, new in standardized:
                print(f"      '{orig}' -> '{new}'")
        else:
            print("   - Column names already in standard format")
        
        # Standardize data types
        for column in self.data.columns:
            # Try to convert string numbers to numeric
            if self.data[column].dtype == 'object':
                # Check if it's numeric data stored as string
                sample = self.data[column].dropna().head(100)
                numeric_count = 0
                for val in sample:
                    try:
                        # Clean common numeric formatting
                        cleaned_val = str(val).replace(',', '').replace('$', '').replace('%', '')
                        float(cleaned_val)
                        numeric_count += 1
                    except:
                        pass
                
                if numeric_count > len(sample) * 0.8:  # 80% numeric
                    try:
                        # Clean and convert to numeric
                        self.data[column] = (self.data[column].astype(str)
                                           .str.replace(',', '', regex=False)
                                           .str.replace('$', '', regex=False)
                                           .str.replace('%', '', regex=False))
                        self.data[column] = pd.to_numeric(self.data[column], errors='coerce')
                        print(f"   - Converted '{column}' to numeric")
                    except Exception as e:
                        print(f"   - Could not convert '{column}' to numeric: {e}")
    
    def detect_outliers(self, method='iqr', threshold=1.5):
        """Detect outliers in numeric columns."""
        print(f"\n[INFO] Detecting Outliers (method: {method})...")
        
        numeric_columns = self.data.select_dtypes(include=[np.number]).columns
        outlier_info = {}
        
        for column in numeric_columns:
            outliers = []
            
            if method == 'iqr':
                Q1 = self.data[column].quantile(0.25)
                Q3 = self.data[column].quantile(0.75)
                IQR = Q3 - Q1
                
                # Handle case where IQR is 0 (all values are the same)
                if IQR == 0:
                    print(f"   - {column}: No outliers (all values are identical)")
                    continue
                
                lower_bound = Q1 - threshold * IQR
                upper_bound = Q3 + threshold * IQR
                
                outlier_mask = (self.data[column] < lower_bound) | (self.data[column] > upper_bound)
                outliers = self.data[outlier_mask].index.tolist()
            
            elif method == 'zscore':
                mean_val = self.data[column].mean()
                std_val = self.data[column].std()
                
                # Handle case where standard deviation is 0
                if std_val == 0:
                    print(f"   - {column}: No outliers (no variance)")
                    continue
                
                z_scores = np.abs((self.data[column] - mean_val) / std_val)
                outlier_mask = z_scores > threshold
                outliers = self.data[outlier_mask].index.tolist()
            
            if outliers:
                outlier_info[column] = {
                    'count': len(outliers),
                    'indices': outliers[:10],  # Store first 10 indices
                    'percentage': round((len(outliers) / len(self.data)) * 100, 2)
                }
                print(f"   - {column}: {len(outliers)} outliers ({outlier_info[column]['percentage']}%)")
        
        self.report['outliers_flagged'] = outlier_info
        
        # Add outlier flag column
        if outlier_info:
            self.data['outlier_flag'] = False
            for column, info in outlier_info.items():
                self.data.loc[info['indices'], 'outlier_flag'] = True
            print(f"   - Added 'outlier_flag' column to dataset")
        
        return outlier_info
    
    def generate_report(self):
        """Generate a comprehensive cleaning report."""
        print("\n[INFO] Generating Cleaning Report...")
        
        self.cleaned_shape = self.data.shape
        self.report['dropped_rows'] = self.original_shape[0] - self.cleaned_shape[0]
        
        report_lines = [
            "=" * 60,
            "         DATA CLEANING & PREPROCESSING REPORT",
            "=" * 60,
            f"Processing Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "DATASET OVERVIEW:",
            f"  * Original Shape: {self.original_shape[0]} rows x {self.original_shape[1]} columns",
            f"  * Final Shape: {self.cleaned_shape[0]} rows x {self.cleaned_shape[1]} columns",
            f"  * Rows Dropped: {self.report['dropped_rows']}",
            f"  * Data Reduction: {round((self.report['dropped_rows']/self.original_shape[0])*100, 2)}%",
            "",
        ]
        
        # Missing values section
        if self.report['missing_values']:
            report_lines.extend([
                "MISSING VALUES HANDLED:",
                f"  * Columns with missing values: {len(self.report['missing_values'])}"
            ])
            for col, info in self.report['missing_values'].items():
                report_lines.append(f"    - {col}: {info['count']} missing ({info['percentage']}%)")
        else:
            report_lines.append("MISSING VALUES: None found")
        
        report_lines.append("")
        
        # Duplicates section
        report_lines.extend([
            "DUPLICATES:",
            f"  * Duplicate rows removed: {self.report['duplicates_removed']}",
            ""
        ])
        
        # Column standardization section
        if self.report['columns_standardized']:
            report_lines.extend([
                "COLUMN STANDARDIZATION:",
                f"  * Columns renamed: {len(self.report['columns_standardized'])}"
            ])
            for orig, new in self.report['columns_standardized']:
                report_lines.append(f"    - '{orig}' -> '{new}'")
        else:
            report_lines.append("COLUMN STANDARDIZATION: No changes needed")
        
        report_lines.append("")
        
        # Outliers section
        if self.report['outliers_flagged']:
            total_outliers = sum(info['count'] for info in self.report['outliers_flagged'].values())
            report_lines.extend([
                "OUTLIERS DETECTED:",
                f"  * Columns with outliers: {len(self.report['outliers_flagged'])}",
                f"  * Total outlier records: {total_outliers}"
            ])
            for col, info in self.report['outliers_flagged'].items():
                report_lines.append(f"    - {col}: {info['count']} outliers ({info['percentage']}%)")
        else:
            report_lines.append("OUTLIERS: None detected")
        
        report_lines.extend([
            "",
            "DATA TYPES AFTER CLEANING:",
        ])
        
        for dtype in self.data.dtypes.value_counts().index:
            count = self.data.dtypes.value_counts()[dtype]
            report_lines.append(f"  * {dtype}: {count} columns")
        
        report_lines.extend([
            "",
            "=" * 60,
            "Report generated successfully!",
            "=" * 60
        ])
        
        return "\n".join(report_lines)
    
    def save_results(self, output_prefix='cleaned_data'):
        """Save cleaned dataset and report."""
        print(f"\n[SAVE] Saving Results...")
        
        # Save cleaned dataset
        data_filename = f"{output_prefix}.csv"
        self.data.to_csv(data_filename, index=False)
        print(f"   - Cleaned dataset saved as: {data_filename}")
        
        # Save report
        report_content = self.generate_report()
        report_filename = f"{output_prefix}_report.txt"
        with open(report_filename, 'w') as f:
            f.write(report_content)
        print(f"   - Cleaning report saved as: {report_filename}")
        
        return data_filename, report_filename
    
    def clean_dataset(self, file_path, missing_strategy='smart', outlier_method='iqr', 
                     outlier_threshold=1.5, output_prefix='cleaned_data'):
        """Main method to clean the entire dataset."""
        print("[START] Starting Automated Data Cleaning Process...")
        print("=" * 50)
        
        # Load data
        if not self.load_data(file_path):
            return False
        
        # Analyze and handle missing values
        self.analyze_missing_values()
        self.handle_missing_values(strategy=missing_strategy)
        
        # Remove duplicates
        self.remove_duplicates()
        
        # Standardize columns
        self.standardize_columns()
        
        # Detect outliers
        self.detect_outliers(method=outlier_method, threshold=outlier_threshold)
        
        # Save results
        data_file, report_file = self.save_results(output_prefix)
        
        print("\n[COMPLETE] Data cleaning completed successfully!")
        print(f"   Files: {data_file}")
        print(f"   Report: {report_file}")
        
        return True

# Example usage and demonstration
if __name__ == "__main__":
    # Create sample dirty data for demonstration
    def create_sample_data():
        """Create a sample dataset with common data quality issues."""
        np.random.seed(42)
        
        data = {
            'Customer ID': [f'CUST_{i:03d}' for i in range(1000)] + [None] * 50,
            'Customer Name ': ['John Smith', 'Jane Doe', 'Bob Johnson'] * 300 + [None] * 150,
            'Age': list(np.random.normal(35, 10, 900)) + [None] * 100 + [150, 200, -5] * 16 + [None] * 2,
            'Annual Income$': [f'${x:,.0f}' for x in np.random.normal(50000, 15000, 800)] + [None] * 200 + ['$1,000,000'] * 50,
            'Purchase-Date': pd.date_range('2020-01-01', periods=900).tolist() + [None] * 150,
            'Product Category': ['Electronics', 'Clothing', 'Books', 'Home'] * 200 + [None] * 250,
            'Order Total': list(np.random.normal(100, 50, 850)) + [None] * 150 + [5000] * 50,
        }
        
        df = pd.DataFrame(data)
        
        # Add some duplicate rows
        duplicates = df.iloc[:20].copy()
        df = pd.concat([df, duplicates], ignore_index=True)
        
        # Save sample data
        df.to_csv('sample_dirty_data.csv', index=False)
        print("[FILE] Sample dirty dataset created: 'sample_dirty_data.csv'")
        return 'sample_dirty_data.csv'
    
    # Demo the data cleaner
    print("Data Cleaning Tool Demo")
    print("=" * 30)
    
import glob
import os

if __name__ == "__main__":
    # Find all CSVs in the current folder
    csv_files = glob.glob("*.csv")

    if not csv_files:
        print("[-] No CSV files found in this folder:", os.getcwd())
    else:
        print("Available CSV files:")
        for i, file in enumerate(csv_files, start=1):
            print(f"{i}. {file}")

        # Ask user to pick one
        choice = int(input("Enter the number of the file you want to clean: ")) - 1
        my_file = csv_files[choice]
        print(f"[INFO] Selected dataset: {my_file}")

        cleaner = DataCleaner()
        cleaner.clean_dataset(
            file_path=my_file,
            missing_strategy="smart",
            outlier_method="iqr",
            outlier_threshold=1.5,
            output_prefix=my_file.replace(".csv", "_cleaned")
        )


    
    print("\n" + "="*50)
    print("Demo completed! Check the generated files:")
    print("   * demo_cleaned.csv (cleaned dataset)")
    print("   * demo_cleaned_report.txt (detailed report)")