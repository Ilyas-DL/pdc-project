# ############################################################################
# client.py
# =========
# Author : Liess Gröli (327521)
# ############################################################################

import numpy as np

from commpy.channelcoding import Trellis, conv_encode, viterbi_decode


# g_matrix = np.array([[0o5, 0o7]])  # Adjust memory and generator polynomials as needed
# memory = np.array([2])


# Define the transmitter function
def transmitter(message):
    # Map characters to numbers
    char_set = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .'
    char_to_num = {char: idx for idx, char in enumerate(char_set)}

    # Encode the message into a binary sequence
    binary_sequence = ''.join(format(char_to_num[char], '06b') for char in message)

    # Convert binary sequence to list of integers
    binary_sequence = np.array([int(bit) for bit in binary_sequence])

    # Debug: Print the length of the binary sequence
    print(f"Transmitter: Length of binary sequence: {len(binary_sequence)}")

    # Define the Trellis for convolutional encoding with a rate of 1/10
    g_matrix = np.array([[0o557, 0o663, 0o715, 0o747, 0o561, 0o673, 0o745, 0o577, 0o765, 0o751]])  # Example polynomials
    # g_matrix = np.array([[
    #    0o557, 0o663, 0o715, 0o747, 0o561, 0o673, 0o745, 0o577, 0o765, 0o751,
    #   0o657, 0o767, 0o721, 0o755, 0o563, 0o671, 0o743, 0o567, 0o773, 0o731
    # ]])
    memory = np.array([9])  # Adjust memory to match the number of output bits per input bit
    # memory = np.array([19])  # Adjust memory to match the number of output bits per input bit
    trellis = Trellis(memory=memory, g_matrix=g_matrix)
    encoded_bits = conv_encode(binary_sequence, trellis)

    # Debug: Print the length of the encoded sequence
    print(f"Transmitter: Length of encoded sequence: {len(encoded_bits)}")

    # Convert binary sequence to real-valued vector
    c_i = np.array([1 if bit == 1 else -1 for bit in encoded_bits], dtype=float)

    # Normalize the signal to meet energy constraint
    signal_energy = np.linalg.norm(c_i) ** 2
    max_energy = 40960
    scaling_factor = np.sqrt(max_energy / signal_energy)
    c_i *= scaling_factor

    # Write the encoded message to "input.txt"
    with open("input.txt", "w") as f:
        for value in c_i:
            f.write(f"{value}\n")

    # Debug: Print the length of the signal written to the file
    print(f"Transmitter: Length of signal written to file: {len(c_i)}")


def receiver():
    # Map numbers back to characters
    char_set = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .'
    num_to_char = {idx: char for idx, char in enumerate(char_set)}

    # Read the noisy output from "output.txt"
    with open("output.txt", "r") as f:
        Y = np.array([float(line.strip()) for line in f.readlines()])

    # Determine n from the length of Y
    n = len(Y)
    half = n // 2
    array1, array2 = np.array(Y[:half]), np.array(Y[half:])
    sum_abs_array1 = np.sum(np.abs(array1))
    sum_abs_array2 = np.sum(np.abs(array2))

    # Separate the received signal into its components
    b = int(sum_abs_array2 > sum_abs_array1)
    received_signal = array2 if b == 1 else array1

    # Scale back the received signal
    received_energy = np.linalg.norm(received_signal) ** 2
    max_energy = 40960
    scaling_factor = np.sqrt(max_energy / received_energy)
    received_signal /= scaling_factor

    # Convert received signal to binary sequence
    decoded_bits = ''.join('1' if value > 0 else '0' for value in received_signal)

    # Convert binary sequence to list of integers
    received_bits = np.array([int(bit) for bit in decoded_bits])

    # Debug: Print the length of the received binary sequence
    print(f"Receiver: Length of received binary sequence: {len(received_bits)}")

    # Define the Trellis for Viterbi decoding with a rate of 1/10
    g_matrix = np.array([[0o557, 0o663, 0o715, 0o747, 0o561, 0o673, 0o745, 0o577, 0o765, 0o751]])  # Example polynomials
    # g_matrix = np.array([[
    #    0o557, 0o663, 0o715, 0o747, 0o561, 0o673, 0o745, 0o577, 0o765, 0o751,
    #    0o657, 0o767, 0o721, 0o755, 0o563, 0o671, 0o743, 0o567, 0o773, 0o731
    # ]])
    memory = np.array([9])  # Adjust memory to match the number of output bits per input bit
    # memory = np.array([19])  # Adjust memory to match the number of output bits per input bit
    trellis = Trellis(memory=memory, g_matrix=g_matrix)
    decoded_bits = viterbi_decode(received_bits, trellis, tb_depth=50)  # Adjust traceback depth as needed

    # Debug: Print the length of the decoded binary sequence
    print(f"Receiver: Length of decoded binary sequence: {len(decoded_bits)}")

    # Map the binary sequence back to characters
    decoded_message = ''.join(
        num_to_char[int(''.join(map(str, decoded_bits[i:i + 6])), 2)] for i in range(0, len(decoded_bits), 6))

    # Trim the decoded message to the expected length
    expected_length = 40
    decoded_message = decoded_message[:expected_length]
    return decoded_message


def generate_polynomials(k, constraint_length=3):
    polynomials = []
    for _ in range(k):
        # Generate a random polynomial with the given constraint length
        polynomial = np.random.randint(1, 2 ** constraint_length)
        polynomials.append(polynomial)
    return np.array(polynomials).reshape((k, 1))


def transmitter_generate(message):
    # Map characters to numbers
    char_set = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .'
    char_to_num = {char: idx for idx, char in enumerate(char_set)}

    # Encode the message into a binary sequence
    binary_sequence = ''.join(format(char_to_num[char], '06b') for char in message)

    # Convert binary sequence to list of integers
    binary_sequence = np.array([int(bit) for bit in binary_sequence])

    # Debug: Print the length of the binary sequence
    print(f"Transmitter: Length of binary sequence: {len(binary_sequence)}")

    # Define the Trellis for convolutional encoding with a rate of 1/k
    k = 10
    g_matrix = generate_polynomials(k)  # Example polynomials
    memory = np.array([k - 1])  # Adjust memory to match the number of output bits per input bit
    trellis = Trellis(memory=memory, g_matrix=g_matrix)
    encoded_bits = conv_encode(binary_sequence, trellis)

    # Debug: Print the length of the encoded sequence
    print(f"Transmitter: Length of encoded sequence: {len(encoded_bits)}")

    # Convert binary sequence to real-valued vector
    c_i = np.array([1 if bit == 1 else -1 for bit in encoded_bits], dtype=float)

    # Normalize the signal to meet energy constraint
    signal_energy = np.linalg.norm(c_i) ** 2
    max_energy = 40000
    scaling_factor = np.sqrt(max_energy / signal_energy)
    c_i *= scaling_factor

    # Write the encoded message to "input.txt"
    with open("input.txt", "w") as f:
        for value in c_i:
            f.write(f"{value}\n")

    # Debug: Print the length of the signal written to the file
    print(f"Transmitter: Length of signal written to file: {len(c_i)}")
    return g_matrix, k


def receiver_generate(g_matrix, k):
    # Map numbers back to characters
    char_set = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 .'
    num_to_char = {idx: char for idx, char in enumerate(char_set)}

    # Read the noisy output from "output.txt"
    with open("output.txt", "r") as f:
        Y = np.array([float(line.strip()) for line in f.readlines()])

    # Determine n from the length of Y
    n = len(Y)
    half = n // 2
    array1, array2 = np.array(Y[:half]), np.array(Y[half:])
    sum_abs_array1 = np.sum(np.abs(array1))
    sum_abs_array2 = np.sum(np.abs(array2))

    # Separate the received signal into its components
    b = int(sum_abs_array2 > sum_abs_array1)
    received_signal = array2 if b == 1 else array1

    # Scale back the received signal
    received_energy = np.linalg.norm(received_signal) ** 2
    max_energy = 40000
    scaling_factor = np.sqrt(max_energy / received_energy)
    received_signal /= scaling_factor

    # Convert received signal to binary sequence
    decoded_bits = ''.join('1' if value > 0 else '0' for value in received_signal)

    # Convert binary sequence to list of integers
    received_bits = np.array([int(bit) for bit in decoded_bits])

    # Debug: Print the length of the received binary sequence
    print(f"Receiver: Length of received binary sequence: {len(received_bits)}")

    # Define the Trellis for Viterbi decoding with a rate of 1/k
    g_matrix = g_matrix
    memory = np.array([k - 1])  # Adjust memory to match the number of output bits per input bit
    trellis = Trellis(memory=memory, g_matrix=g_matrix)
    decoded_bits = viterbi_decode(received_bits, trellis, tb_depth=5 * k)  # Adjust traceback depth as needed

    # Debug: Print the length of the decoded binary sequence
    print(f"Receiver: Length of decoded binary sequence: {len(decoded_bits)}")

    # Map the binary sequence back to characters
    decoded_message = ''.join(
        num_to_char[int(''.join(map(str, decoded_bits[i:i + 6])), 2)] for i in range(0, len(decoded_bits), 6))

    # Trim the decoded message to the expected length
    expected_length = 40
    decoded_message = decoded_message[:expected_length]
    return decoded_message


def compare_messages(reference_message, decoded_message):
    assert len(reference_message) == 40, "Not 40 characters long."
    assert len(decoded_message) == 40, "Not 40 characters long (decoded message)."
    differing_characters = sum(
        1 for ref_char, dec_char in zip(reference_message, decoded_message) if ref_char != dec_char)
    print("Error : " + str(differing_characters))
