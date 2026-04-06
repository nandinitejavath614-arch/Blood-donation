import java.util.*;

class Donor {
    String name;
    String bloodGroup;
    String location;
    int distance;

    Donor(String name, String bloodGroup, String location, int distance) {
        this.name = name;
        this.bloodGroup = bloodGroup;
        this.location = location;
        this.distance = distance;
    }
}

public class BloodDonationSystem {

    static ArrayList<Donor> donors = new ArrayList<>();

    public static void addDonor(String name, String bloodGroup, String location, int distance) {
        donors.add(new Donor(name, bloodGroup, location, distance));
    }

    public static void findDonor(String bloodGroup) {
        Donor nearest = null;

        for (Donor d : donors) {
            if (d.bloodGroup.equalsIgnoreCase(bloodGroup)) {
                if (nearest == null || d.distance < nearest.distance) {
                    nearest = d;
                }
            }
        }

        if (nearest != null) {
            System.out.println("\nNearest Donor Found!");
            System.out.println("Name: " + nearest.name);
            System.out.println("Blood Group: " + nearest.bloodGroup);
            System.out.println("Location: " + nearest.location);
            System.out.println("Distance: " + nearest.distance + " km");
        } else {
            System.out.println("No donor available for this blood group.");
        }
    }

    public static void main(String[] args) {

        Scanner sc = new Scanner(System.in);

        addDonor("Rahul", "A+", "Hyderabad", 5);
        addDonor("Priya", "B+", "Warangal", 10);
        addDonor("Arjun", "O+", "Hyderabad", 3);
        addDonor("Sneha", "AB+", "Karimnagar", 8);

        int choice;

        do {
            System.out.println("\n---- AI Emergency Blood Donation System ----");
            System.out.println("1. Add Donor");
            System.out.println("2. Find Donor");
            System.out.println("3. Exit");

            choice = sc.nextInt();
            sc.nextLine();

            switch (choice) {

                case 1:
                    System.out.print("Enter Name: ");
                    String name = sc.nextLine();

                    System.out.print("Enter Blood Group: ");
                    String bg = sc.nextLine();

                    System.out.print("Enter Location: ");
                    String loc = sc.nextLine();

                    System.out.print("Enter Distance (km): ");
                    int dist = sc.nextInt();

                    addDonor(name, bg, loc, dist);
                    System.out.println("Donor Added Successfully!");
                    break;

                case 2:
                    System.out.print("Enter Required Blood Group: ");
                    String searchBG = sc.nextLine();
                    findDonor(searchBG);
                    break;

                case 3:
                    System.out.println("Thank you!");
                    break;

                default:
                    System.out.println("Invalid choice");
            }

        } while (choice != 3);
    }
}