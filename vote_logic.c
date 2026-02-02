#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int main(int argc, char *argv[]) {

    FILE *fp = fopen("votes.txt", "a");

    int c1 = 0, c2 = 0;

    if(strcmp(argv[1], "CandidateOne") == 0) {
        fprintf(fp, "Vote for Candidate One\n");
        c1 = 1;
    }
    else if(strcmp(argv[1], "CandidateTwo") == 0) {
        fprintf(fp, "Vote for Candidate Two\n");
        c2 = 1;
    }

    fclose(fp);

    // -------- MODULE 6: IOT CLOUD UPLOAD --------
    char command[300];

    sprintf(command,
        "curl -X POST \"https://api.thingspeak.com/update?api_key=6LVZNQWH2BKN2WW6&field1=%d&field2=%d\"",
        c1, c2
    );

    system(command);

    return 0;
}
