# F1 Championship Scenario Calculator

#### Video Demo: https://youtu.be/68pS88PZcx0

#### Description:

Every Formula 1 fan knows the struggle. It is late, in the season your favorite Formula 1 driver is trailing in the Formula 1 standings and you start doing gymnastics: "Okay, if Lando Norris wins every Formula 1 race and Max Verstappen finishes third but then Max Verstappen has a did not finish..."

I made the *F1 Championship Scenario Calculator** because I was tired of not knowing what would happen. The other calculators that are there just add up points. I wanted the **F1 Championship Scenario Calculator** to be a tool that could show me the **"Path to Victory"**, for the *F1 Championship Scenario Calculator**.

This is a web application that is built with Flask. It helps answer one important question: **"What is the bare minimum that needs to happen for my driver or team to win the title?"** The application gets time and historical data from the Ergast API. Then it uses a simulation algorithm to figure out the perfect timeline, for winning.

### Inside the Logic (Design Choices)

The toughest part of this project was not getting information from websites. It was the math part. I had to change the algorithm three times. I think it is really important to talk about the algorithm.

#### 1. The "Greedy" Algorithm

At first I tried to figure out the average difference, in points. This did not work all because it would give me crazy results like Max needs to finish position six every single race. That is something that never actually happens with Max.

I changed my way of thinking to a *"Greedy" approach**. This way of thinking assumes that the other person is doing their best to stop me. The code gives the person the best spot, which is called P2 every time. It only makes them move down the list when they reach a limit, which is called the "Points Cap". This is the point where getting points would make it impossible for the user to win the game. The **"Greedy" approach** is, about thinking that the other person will try to stop me at every turn. This makes a table that looks really real. You see the rival team finishing in place, second place, second place and then all of a sudden they do not finish the last race. The rival team is finishing in place a lot, second place every time and then they have a big problem and do not finish the final race.

#### 2. The "Vettel 2010" Problem (Multi-Way Battles)

I thought the code was done. Then I tried it with the 2025 season. The code had a problem because Max Verstappen was in place and he was fighting against two other drivers, which were Norris and Piastri. My original code only looked at the leader, which was Norris so it did not do anything about Piastri. This meant that Piastri ended up winning the simulation, which was not what I wanted to happen with the code and the 2025 season and Max Verstappen and the other drivers, like Norris and Piastri.

I had to change the way the code works so it goes through every driver that is ahead of the user. The code now figures out a safety limit for every other driver. If you are trying to win a title the code works in a cool way. Soon as it takes care of one driver it moves on to the next one making sure you beat every single driver, in the math.

#### 3. Constructors' Championship

I decided to add a Hard Mode to the project by including the Constructors Championship. This was really tough because teams are different from drivers. Teams get points from two places. The simulation thinks the users team will get a Perfect 1-2 Finish and then it figures out if the other team can still be okay by finishing 3-4. The Constructors Championship is what makes this Hard Mode so tricky, for the project.

#### 4. The "Vibe" (UI & Audio)

Formula One is not about math it is, about the atmosphere. I did not want a white spreadsheet.

* **Camouflage Theme:** I chose a background color, which is `#15151e` and it looks a lot like the empty space around the F1 logo. The F1 logo has this space, around it and I wanted my background to be the same so I picked `#15151e` for the Camouflage Theme.

* **Audio Integration:** I added the F1 theme song to this.. Then I found out that browsers do not allow audio to play automatically. So I had to come up with a solution. I made a floating button that says "Play Theme". It has a really cool pulsing effect. The F1 theme. This button work together to give the user control over what they hear. The user can play the F1 theme song when they want to which is an experience, for them.

### File Structure

So I decided to organize the project in a way. I broke it down into parts and then I figured out how all the parts of the project would fit together. The project is something that I have been working on. I wanted to make sure that the project is easy to understand.

I started by looking at the project as a whole. Then I made a list of all the things that I needed to do to complete the project. The project has a lot of components and I wanted to make sure that I did not forget anything important.

Here is what I did to organize the project:

* I made a list of all the tasks that I needed to complete

* I prioritized the tasks so that I knew what to do

* I created a schedule for the project so that I could stay on track

The project is very important, to me and I want to make sure that the project turns out well.

* **`app.py`**: This is the part of the program. It deals with the Flask routes. Has two big functions that do all the work. These are `analyze_drivers` and `analyze_constructors`. The `app.py` file is where you will find the code that sorts things filters things and runs the "simulation loops. The `app.py` is really important because it handles all of this.

* **`templates/`**:

* `index.html`: This is the page that people see when they visit the site. I used JavaScript to make the menus on this page work well. For example when you type the year "2010" the list of drivers, from "2010" shows up away and you do not have to wait for the whole page to reload. The "2010" driver list appears instantly which is really convenient.

* `results.html`: This is what we have been waiting for. It uses Jinja2 loops to make the simulation table and conditional logic to show the "Target Analysis" text, for example *"Max must finish P4 or worse"*. The `results.html` file is really important because it uses these loops and logic to get the job done. The "Target Analysis" text in `results.html` is what tells us things, like *"Max must finish P4 or worse"*.

* `layout.html`: This is the template. It has all the CSS and the special dark theme. This is so every page of the website looks the same. The `layout.html` template is very important because it makes sure that the dark theme and the global CSS are, on every page.

* **`static/`**:

* `theme.mp3`: The Brian Tyler F1 Theme.

* `logo.avif`: The visual header.

* **`requirements.txt`**: This file has a list of things that the project needs like `flask` `pandas` and `requests` so people can easily get these `flask` `pandas` and `requests` dependencies.

### Closing Thoughts

This project started as a simple calculator but turned into a deep dive into edge-case logic. Handling the tie-breakers (like Piastri vs Norris vs Max in 2025) and ensuring the math held up for the 2025 season was a challenge, but seeing the table generate the correct "Path to Victory" was incredibly satisfying. It’s a tool built by a fan, for fans.