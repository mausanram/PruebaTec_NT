import sys
import argparse
from flask import Flask, request, jsonify
from typing import Optional

# ======================
# LOGIC 
# ======================
class NumberSet:
    """
    Class representing the set of natural numbers from 1 to 100.
    """
    TOTAL_ELEMENTS = 100
    # Gaussian Sum from 1 to 100 is (n * (n + 1)) / 2 = 5050
    EXPECTED_SUM = (TOTAL_ELEMENTS * (TOTAL_ELEMENTS + 1)) // 2

    def __init__(self):
        self._data = set(range(1, self.TOTAL_ELEMENTS + 1))
        self._extracted_value: Optional[int] = None

    def extract(self, number: int) -> None:
        """
        Removes a number from the set.
        """

        if not isinstance(number, int):
            raise ValueError("Input value must be an integer.")
        
        if not (1 <= number <= self.TOTAL_ELEMENTS):
            raise ValueError(f"Number must be between 1 and {self.TOTAL_ELEMENTS}.")

        if number not in self._data:
            if self._extracted_value == number:
                raise ValueError(f"Number {number} has already been extracted.")
            raise ValueError(f"Number {number} is invalid or not present in the set.")

        # Extraction
        self._data.remove(number)
        self._extracted_value = number

    def find_missing(self) -> int:
        """
        Calculates the missing number using the difference of sums.
        """
        # Math Algorithm: Expected Sum (5050) - Current Sum = Missing Number
        current_sum = sum(self._data)
        missing = self.EXPECTED_SUM - current_sum
        
        # If missing is 0, the set is full
        if missing == 0:
            return 0 
        return missing

    def reset(self) -> None:
        """Resets the set to its original state."""
        self._data = set(range(1, self.TOTAL_ELEMENTS + 1))
        self._extracted_value = None


# ==========================================
# API LAYER 
# ==========================================
app = Flask(__name__)
number_set = NumberSet()

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "info": "Number Extraction API",
        "endpoints": {
            "POST /extract": {"body": {"number": "int"}},
            "GET /missing": "Returns the extracted number",
            "POST /reset": "Resets the set to 1-100"
        }
    })

@app.route('/extract', methods=['POST'])
def extract_number():
    data = request.get_json()
    
    if not data or 'number' not in data:
        return jsonify({'error': 'Invalid payload. Expected {"number": <int>}'}), 400

    try:
        val = data['number']
        # Floats acting as ints
        if isinstance(val, float) or not isinstance(val, int): 
             raise ValueError("Value must be an integer, not a decimal/float.")
             
        number_set.extract(val)
        return jsonify({'message': f'Number {val} successfully extracted.'}), 200

    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': 'Internal Server Error.'}), 500

@app.route('/missing', methods=['GET'])
def get_missing():
    missing = number_set.find_missing()
    if missing == 0:
        return jsonify({'message': 'The set is full. No numbers extracted yet.'})
    return jsonify({'missing_number': missing})

@app.route('/reset', methods=['POST'])
def reset_set():
    number_set.reset()
    return jsonify({'message': 'Reset successfully.'}), 200


# ==========================================
# ENTRY POINT 
# ==========================================
if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Technical Test: Number Extraction")
    
    # Run server OR run CLI test
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--server', action='store_true', help="Starts the Flask API server")
    group.add_argument('--extract', type=int, help="CLI (Command Line) Mode: Extracts a number and calculates the missing one")

    args = parser.parse_args()

    if args.server:
        print("==== Starting API Server ====")
        app.run(debug=True, port=5000)
    
    elif args.extract:
        # CLI Mode Implementation
        print(f"CLI Mode: Attempting to extract {args.extract}...")
        try:
            cli_set = NumberSet()
            cli_set.extract(args.extract)
            print(f"Success: Extracted {args.extract}")
            
            calculated = cli_set.find_missing()
            print(f"Verification: System calculated missing number as: {calculated}")
            
            if calculated == args.extract:
                print("TEST PASSED: Calculation matches the extracted number.")
            else:
                print("ERROR: Calculation mismatch.")
                
        except ValueError as e:
            print(f"Validation Error: {e}")
            
    else:
        # If no arguments provided, show help
        parser.print_help()