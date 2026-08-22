const answerBox = document.getElementById("answer");
const wordCount = document.getElementById("word-count");


if (answerBox) {

    answerBox.addEventListener("input", function () {

        const text = answerBox.value.trim();

        if (text === "") {

            wordCount.textContent = "0 words";

        } else {

            const words = text.split(/\s+/);

            wordCount.textContent =
                words.length + " words";

        }

    });

}


function submitAnswer() {

    const answer = document.getElementById("answer").value.trim();

    if (answer === "") {

        alert("Please write your answer first.");

        return;

    }

    alert("Answer submitted successfully!");

}
